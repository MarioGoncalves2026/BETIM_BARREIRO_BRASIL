# Foram definidas várias queries para extrair dados específicos do projeto "BETIM6-BARREIRO".

ElectricalV2 = {
    'query': {"project_id":"BETIM6-BARREIRO"},
    'proj': {"raw_values":1, "datetime":1}
}
# consulta documentos na coleção que possuem "project_id": "BETIM6-BARREIRO" e que retorna apenas os campos raw_values e datetime.

WeatherV2 = [
    {
        "$match":{"project_id": "BETIM6-BARREIRO"}
    },
    {
        "$project":{
            "datetime":"$datetime_request",
            "AvgAir_temp": {"$avg": "$data.air_temp"},
            "AvgRelat_Hum":{"$avg": "$data.relative_humidity"},
            "AvgWind_speed": {"$avg": "$data.wind_speed"},
            "AvgWind_dir": {"$avg": "$data.wind_dir"},
            "AvgDiffuse_radiation": {"$avg": "$data.diffuse_radiation"},
            "AvgDirect_radiation": {"$avg": "$data.direct_radiation"},
            "AvgPrecipitation": {"$avg": "$data.precipitation"},
            "AvgParticular_material": {"$avg": "$data.particular_material"},
            "AvgHeavy_rain": {"$avg": "$data.heavy_rain"},
            "MaxAir_temp": {"$max": "$data.air_temp"},
            "MaxRelat_Hum": {"$max": "$data.relative_humidity"},
            "MaxDiffuse_radiation": {"$max": "$data.diffuse_radiation"},
            "MaxDirect_radiation": {"$max": "$data.direct_radiation"},
            "MaxWind_speed": {"$max": "$data.wind_speed"},
            "MinWind_speed": {"$min": "$data.wind_speed"},
            "MaxThunderstorm_warning": {"$max": "$data.thunderstorm_warning"}
            }
    }
]

# realiza uma pipeline de agregação para obter estatísticas meteorológicas. Calcula valores médios ($avg), máximos ($max) e mínimos ($min) para variáveis meteorologicas

ProcessingCriticalV2 = [
    {
        '$match': {'project_id':"BETIM6-BARREIRO"}
    },
    {
        '$project':{
            "datetime": "$datetime",
            "value":{'$sum': "$data"}
        }
    }
]

# Projeta 2 campos: datetime: mantém o campo original datetime. Value: Soma ($sum) todos os valores dentro de "data".