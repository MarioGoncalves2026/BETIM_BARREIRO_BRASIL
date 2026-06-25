import data_processing_utils as dp_utils
from prophet import Prophet
from xgboost import XGBRegressor
import pandas as pd


# Objetivo: Utilizar o modelo Prophet para previsão de séries temporais de potência elétrica.
class prophet_forecaster:
    """Wrapper for Prophet base model with data processing methods to format accordingly
    """

    # A classe prophet_forecaster é um wrapper (empacotador) que facilita o uso do Facebook Prophet. 
    # Ele realiza pré-processamento dos dados, lida com regressores externos e executa a previsão com um modelo Prophet treinado.


    # def __init__(self, target, external_regressors, model_params):
    #     self.target = target
    #     self.external_regressors = external_regressors

    #     self.base_model = Prophet(**model_params)
    #     if external_regressors:
    #         for regressor in external_regressors:
    #             self.base_model.add_regressor(regressor)

    def __init__(self, target, external_regressors, model_params, holidays=None): # inicia a classe (variavel target, regressores, (parametros - sazonalidade e IC) e feriados, ...)
        self.target = target
        self.external_regressors = external_regressors # (Regressoras externas para o modelo)

        self.base_model = Prophet(**model_params, holidays=holidays) #  Instância do modelo Prophet com parâmetros fornecidos e feriados opcionais.
        if external_regressors:
            for regressor in external_regressors:
                self.base_model.add_regressor(regressor) # Adiciona regressoras externas ao modelo Prophet, se houver.

    def __preprocess_series(self, df): # Método para pré-processar a série temporal
        df = df.copy()                 # Cria uma cópia do DataFrame.
        df = dp_utils.select_power_target(df, self.target) # Seleciona a target.
        df = dp_utils.format_for_prophet(df, self.target) # Formata os dados para o formato exigido pelo Prophet (ds para datas e y para valores)

        # O Profet precisa de regressores externos sem NANs, então use ambos os métodos de preenchimento para garantir que não haja nans em nenhum ponto
        # Preenche valores nulos nas regressoras externas com o método forward fill (valor anterior) (ffill) e backward fill (valor posterior) (bfill)
        df.loc[:, self.external_regressors] = df.loc[:, self.external_regressors].ffill()
        df.loc[:, self.external_regressors] = df.loc[:, self.external_regressors].bfill()
        return df
    
    def fit(self, past_data): # Treina modelo com dados historicos
        self.base_model.fit(self.__preprocess_series(past_data))

    def predict(self, future_data): # gera previsões e retorna o DataFrame com os valores previstos (yhat)
        return self.base_model.predict(self.__preprocess_series(future_data))
    
"""A classe prophet_forecaster facilita o uso do Prophet para prever séries temporais de potência elétrica. 
Ela automatiza o pré-processamento, evita NaNs, adiciona regressores externos e permite um fluxo simplificado de treinamento e previsão"""


# Objetivo: Utilizar o modelo XGBoost para previsão de séries temporais de potência elétrica.
class XGB_forecaster:
    """Wrapper for XGB base model with data processing methods to format accordingly
    """

    # Essa classe encapsula o modelo XGBoost Regressor, que é um modelo baseado em árvores de decisão para previsão de séries temporais.

    def __init__(self, target, external_regressors, model_params): # Inicializa a classe com os mesmos parâmetros do Prophet.
        self.target = target                            
        self.external_regressors = external_regressors # Regressoras externas para o modelo.
        self.base_model = XGBRegressor(**model_params) # Utiliza a Instância do modelo XGBRegressor com parâmetros fornecido

    def __preprocess_series(self, df): # Método para pré-processar a série temporal
        df = df.copy()                 # Cria uma cópia do DataFrame.
        df = dp_utils.select_power_target(df, self.target) # Seleciona a target.
        df = df.loc[:, df.columns.isin(self.external_regressors + [self.target])] # Filtra as colunas para incluir apenas as regressoras externas e a target
        df = dp_utils.add_time_features(df) # Adiciona características de tempo ao DataFrame (mes, dia, hora).
        return df
    
    # XGB does not have support for error bands in regression, so add custom function for this
    def __add_forecast_bounds(self, df): # Método para adicionar intervalos de previsão
        df = df.copy() # Cria uma cópia do DataFrame.
        # Temporary error to plot error bands (need to change in the future)
        fixed_error = 1316965 * 8 # Adiciona um erro fixo para criar intervalos de previsão, superior e inferior (yhat_upper e yhat_lower).
        df['yhat_upper'] = df['yhat'] + fixed_error
        df['yhat_lower'] = df['yhat'] - fixed_error
        return df
    
    # Como o XGBoost não gera intervalos de incerteza, esse método adiciona faixas de erro fixas (yhat_upper e yhat_lower).
    # ULTRAPASSADO POR IC=
    
    def fit(self, past_data): # Ajusta o modelo XGBRegressor aos dados historicos pré-processados. São fornecidos os dados historicos das coleções
        data = self.__preprocess_series(past_data) # Pré-processa os dados.
        data = data.loc[~data[self.target].isnull()] # Remove linhas onde o alvo é nulo.
        y = data[self.target] # Separa o alvo (y) e as características (X).
        X = data.loc[:, ~data.columns.isin([self.target])]
        self.base_model.fit(X, y) # Treina o modelo XGBRegressor.

    def predict(self, future_data): # Faz previsões usando os dados de entrada
        data = self.__preprocess_series(future_data).drop(columns=self.target) # Pré-processa os dados preditivos e remove a coluna alvo.
        predictions = pd.DataFrame() # Cria um DataFrame de previsões.
        # mesmo formato do profet para facilitar a plotagem entre os dois modelos
        predictions['yhat'] = self.base_model.predict(data) # Adiciona a previsão (yhat) e a data (ds).
        predictions['ds'] = data.index
        predictions = self.__add_forecast_bounds(predictions) # Adiciona intervalos de previsão.
        return predictions # Retorna o DataFrame de previsões.
    

"""RESUMO: São utilizados os dados históricos para ajustar (treinar) os modelos Prophet e XGBoost. 
OS dados preditivos de meteorologia e DLR para prever a potência elétrica futura. 
Os métodos de pré-processamento garantem que os dados estejam no formato correto para cada modelo, 
e os métodos de previsão retornam as estimativas de potência elétrica futura."""