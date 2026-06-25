import pandas as pd
import numpy as np
from prophet import Prophet, serialize

def get_formated_missing_periods(in_df, tresh_timedelta_str):
    """Find missing periods in the data that are larger than tresh_timedelta_str and
    returns them formated to be used in the regularize_series function as start and end date pairs.

    Args:
        in_df (DF): Dataframe with a sorted datetime index
        tresh_timedelta_str (Timedelta str): Treshold period to search missing values greater than

    Returns:
        list: List of lists with 2 values containing start and end dates for periods. 
        Eg: [['start', 'end'], ...]
    """
    df = in_df.copy()
    # Delta from date before
    df['dif'] = df.index.to_series().diff()
    # Only keep periods greater that tresh_timedelta_str
    missing_periods_idxs = df[df['dif'] > tresh_timedelta_str].index
    # get their integer positions
    int_missing_periods_idxs = np.where(df.index.isin(missing_periods_idxs))[0]
    
    missing_periods = []
    # Loop to get start and end dates for each selected missing period
    for int_idx in int_missing_periods_idxs:
        missing_periods.append([str(df.index[int_idx-1]), str(df.index[int_idx])])
    
    return missing_periods


# Identifica e retorna períodos de tempo ausentes em um DataFrame, considerando um limite mínimo (tresh_timedelta_str)
# Copia o DataFrame de entrada para evitar modificações no original.
# Calcula a diferença de tempo (dif) entre os índices (que devem estar ordenados).
# Filtra os períodos ausentes maiores que o limite tresh_timedelta_str.
# Identifica os índices dos períodos ausentes.
# Cria uma lista contendo os intervalos de tempo ausentes, formatando cada um como ['start', 'end'], onde:
    # start: Última data válida antes da lacuna.
    # end: Primeira data válida após a lacuna.

# ARGUMENTOS
# in_df: DataFrame de entrada, que deve ter um índice de tempo (datetime index) ordenado.
# tresh_timedelta_str: Um limite de tempo (exemplo: "1H", "30min", "1D") para identificar intervalos ausentes.

# RETORNO
# Uma lista de listas, onde cada sublista contém a data de início e de fim de uma lacuna.

# SAIDA
# [['2024-01-01 01:00:00', '2024-01-01 04:00:00']]


def regularize_series(df, freq, exclude_ranges=None, start_date=None, end_date=None):
    """Receives a time indexed dataframe with irrgular intervals and
    linearly interpolates it to get to a specified regular frequency

    Args:
        df (pd.DataFrame): Input DF, must be indexed by a sorted datetime
        freq (str): pandas frequency string to regularize
        exclude_ranges (list, optional): List of string representations of  
        datetime ranges to exclude from interpolation. Intervals inside the ranges
        will still be regularized, but will be returned as NAN. 
        Must be in this format: [['start', 'end'], ...] 
        Defaults to None.
        start_date (pd.Timestamp): Date to begin regularized DF, 
        if None defaults to start of df. Defaults to None.
        end_date (pd.Timestamp): Date to end regularized DF, 
        if None defaults to end of df. Defaults to None.

    Returns:
        DF: Input Dataframe with regular frequency
    """
    if start_date is None: start_date = df.index.min()
    if end_date is None: end_date = df.index.max()

    # Saves original nan idxs in the data for cases where there are Nan values
    # in a column that should not be interpolated 
    # (eg: A single circuit is shut down (NANs) while the other has data)
    nan_idxs = {}
    for column in df.columns:
        nan_idxs[column] = df[column][df[column].isnull()].index

    # Create regular time series with no values
    reg_freq = pd.DataFrame(index=pd.date_range(start_date, end_date, freq=freq))
    # Combine both to get a df with all datetimes
    df_add_reg_freq = pd.merge(df, reg_freq, left_index=True, right_index=True, how='outer')

    # Removes rows from periods to not interpolate
    if exclude_ranges is not None:
        try:
            for exclude_range in exclude_ranges:
                df_add_reg_freq = df_add_reg_freq.loc[
                    (df_add_reg_freq.index <= exclude_range[0]) |
                    (df_add_reg_freq.index >= exclude_range[1])]
        except: raise ValueError('exclude_dates must be in format [[start, end], ...]')
    
    # Interpolate to get values at each regular interval
    df_add_reg_freq.interpolate(method='time', inplace=True)
    # Add back removed period but with regular intervals with NaNs
    df_add_reg_freq = pd.merge(df_add_reg_freq, reg_freq, left_index=True, right_index=True, how='outer')
    # # Remove datetimes out of the regular interval
    df_add_reg_freq = df_add_reg_freq.loc[df_add_reg_freq.index.isin(reg_freq.index)]
    df_add_reg_freq.index.set_names(df.index.name, inplace=True)

    # Substitute wrongly interpolated Nans using original missing indexes for each column
    for column in nan_idxs.keys():
        df_add_reg_freq.loc[df_add_reg_freq.index.isin(nan_idxs[column]), column] = np.nan
    
    return df_add_reg_freq


# A função regularize_series é usada para transformar uma série temporal com intervalos irregulares 
# em uma série com intervalos regulares, aplicando interpolação linear nos dados. 
# Ela permite também excluir certos períodos da interpolação e customizar os intervalos de tempo desejados.

# Parâmetros de entrada:

# df: DataFrame com um índice de tempo (datetime index) ordenado, que contém os dados a serem regularizados.
# freq: A frequência desejada para a série regularizada (ex: "15T" para 15 minutos, "1H" para 1 hora, etc.).
# exclude_ranges: (opcional) Listas de intervalos de tempo que não devem ser interpolados. Esses períodos serão substituídos por NaN.
# start_date: (opcional) A data de início para a série regularizada. Se None, usa a data mínima do DataFrame.
# end_date: (opcional) A data de fim para a série regularizada. Se None, usa a data máxima do DataFrame.

# Processamento:

# Define o start_date e end_date para a regularização (se não forem especificados).
# Salva os índices onde os valores são NaN para garantir que esses valores não sejam interpolados erroneamente.
# Cria um DataFrame reg_freq com um intervalo regular de tempo com base na freq especificada.
# Combina a série original (df) com a série regularizada (reg_freq) usando um merge para garantir que todos os intervalos de tempo estejam presentes.
# Exclui períodos especificados em exclude_ranges da interpolação.
# Realiza a interpolação linear nos valores da série temporal para preencher os intervalos regulares.
# Restaura os valores NaN para os períodos que foram originalmente NaN no DataFrame de entrada.
# Garante que os dados estejam no intervalo de tempo regular e com o índice correto.

# Retorno:
# Um DataFrame com a série regularizada, onde os valores ausentes foram interpolados, e os períodos especificados em exclude_ranges permaneceram como NaN.


# SAIDA:
#                        value
# 2024-01-01 00:00:00    1.0
# 2024-01-01 01:00:00    2.0
# 2024-01-01 02:00:00    2.5
# 2024-01-01 03:00:00    NaN
# 2024-01-01 04:00:00    NaN
# 2024-01-01 05:00:00    4.0
# 2024-01-01 06:00:00    5.0




def calc_apparent_powers(df, active, reactive):
    return np.sqrt(df[active]**2 + df[reactive]**2)


def drop_electrical_columns(df):
    drop_columns = [
    'line_1_local_voltage_phaseBr', 'line_1_local_voltage_phaseVm',
    'line_1_local_voltage_phaseAz', 'line_1_local_current_phaseBr',
    'line_1_local_current_phaseVm', 'line_1_local_current_phaseAz',
    ]

    df['line_1_local_power_apparent'] = calc_apparent_powers(
        df, 'line_1_local_power_active', 'line_1_local_power_reactive')

    drop_powers = [
        'line_1_local_power_active', 'line_1_local_power_reactive']
    
    return df.drop(columns = drop_columns+drop_powers)

# Criação de uma lista de colunas a serem removidas:
# Cálculo da Potência Aparente:
# Criação de uma lista de colunas de potência a serem descartadas:
# Remoção das colunas do DataFrame:



def format_for_prophet(df, target_name):
    df['ds'] = df.index
    return df.rename(columns={target_name:'y'})

# A função format_for_prophet prepara um DataFrame para ser usado no modelo Prophet, que é uma ferramenta de modelagem de séries temporais desenvolvida pelo Facebook. 
# O modelo Prophet exige que os dados sejam fornecidos em um formato específico, com duas colunas principais: uma para a data (chamada de ds) e outra para o valor da série temporal (chamada de y).

# Adiciona a coluna ds que deverá ser a coluna de datetime
# Renomeia a coluna do alvo para y que o prophet usará para prever

# SAIDA:
#           ds  y
# 2023-01-01  10
# 2023-01-02  20
# 2023-01-03  15
# 2023-01-04  25
# 2023-01-05  30


def add_time_features(df):
    df = df.copy()
    df['minute'] = df.index.minute
    df['hour'] = df.index.hour
    df['dayofweek'] = df.index.dayofweek
    df['quarter']  = df.index.quarter
    df['dayofyear'] = df.index.dayofyear
    df['year'] = df.index.year
    return df

# A função add_time_features adiciona várias características temporais ao DataFrame
# Cria uma cópia sem alteração do df original
# Adiciona várias colunas de informação temporal

# SAIDA:

#                      demand  minute  hour  dayofweek  quarter  dayofyear  year
# 2023-01-01 10:00:00      10      0    10          6        1          1  2023
# 2023-01-01 11:00:00      20      0    11          6        1          2  2023
# 2023-01-01 12:00:00      15      0    12          6        1          3  2023
# 2023-01-01 13:00:00      25      0    13          6        1          4  2023
# 2023-01-01 14:00:00      30      0    14          6        1          5  2023



def select_power_target(df, target):
    non_target = [
        'line_1_local_power_apparent']
    non_target.remove(target)
    return df.drop(columns = non_target)

# A função select_power_target é utilizada para selecionar uma coluna específica de potência (como ativo ou reativo) de um DataFrame, 
# removendo todas as outras colunas relacionadas à potência, exceto a coluna especificada como "target".

# Define uma lista de colunas não-alvo (non_target): A lista inicial contém a coluna 'line_1_local_power_apparent', que é uma coluna de potência aparente.
# Remove o target da lista non_target: A coluna target (que é passada como argumento para a função) é removida da lista non_target. Isso é feito para garantir que a coluna alvo não seja excluída no próximo passo.
# Retorna o DataFrame sem as colunas não-alvo: O DataFrame resultante é retornado, mas com todas as colunas, exceto aquelas listadas em non_target.

# SAIDA: 

#    line_1_local_power_active
# 0                        10
# 1                        20
# 2                        30


def extract_params(pr_model):
    return {attr: getattr(pr_model, attr) for attr in serialize.SIMPLE_ATTRIBUTES}

# A função extract_params tem como objetivo extrair os parâmetros de um modelo treinado (como um modelo do Prophet) e retorná-los em forma de dicionário.
# Itera sobre os atributos do modelo Prophet:
# Extrai o valor de cada atributo:
# Retorna um dicionário:

# {
#     'growth': 'linear', 
#     'changepoint_prior_scale': 0.05, 
#     'seasonality_prior_scale': 10.0, 
#     'holidays_prior_scale': 10.0,
#     'seasonality_mode': 'additive',
#     'changepoint_range': 0.8, 
#     'yearly_seasonality': True, 
#     'weekly_seasonality': True, 
#     'daily_seasonality': True
# }