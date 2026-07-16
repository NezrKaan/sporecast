import requests
import json
import pandas as pd

def get_location():
    latitude = input("Enter your latitude: ")
    longitude = input("Enter your longitude: ")
    return latitude, longitude

def get_weather_data(latitude, longitude):
    url = f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&daily=temperature_2m_min,precipitation_sum,temperature_2m_max&hourly=temperature_2m,relative_humidity_2m,wind_speed_10m,et0_fao_evapotranspiration&models=ukmo_seamless&timezone=auto&past_days=14&forecast_days=3"
    get = requests.get(url)
    data = get.json()
    daily_dataframe = pd.DataFrame(data['daily'])
    hourly_dataframe = pd.DataFrame(data['hourly'])
    return daily_dataframe, hourly_dataframe

def clamp(x, low, high):
    return min(max(x, low), high)

def water_balance_score(daily_dataframe, hourly_dataframe):
    total_rain = daily_dataframe.head(14) ['precipitation_sum'].sum(skipna=True)
    total_et0 = hourly_dataframe.head(14 * 24) ['et0_fao_evapotranspiration'].sum(skipna=True)
    balance = (total_rain - total_et0) / 25
    score = clamp(balance, 0, 1)
    return score

def temp_score(daily_dataframe):
    avg_temp = daily_dataframe.head(14)['temperature_2m_min'].mean(skipna=True)
    if avg_temp < 8:
        score = 0
        return score
    elif avg_temp > 18:
        score = 0
        return score
    else:
        avg_w1_min_temp = daily_dataframe.iloc[0:7] ['temperature_2m_min'].mean(skipna=True)
        avg_w2_min_temp = daily_dataframe.iloc[7:14] ['temperature_2m_min'].mean(skipna=True)
        temp_drop = avg_w1_min_temp - avg_w2_min_temp
        trigger = clamp(temp_drop / 3, 0, 1)
        distance = abs(avg_temp - 13)
        window = 1 - (distance / 5)
        window = clamp(window, 0, 1)
        score =  trigger * window
        return score

def humidity_score(hourly_dataframe):
    future_humidity = hourly_dataframe.tail(72)
    avg_future_humidity = future_humidity ['relative_humidity_2m'].mean(skipna=True)
    score = (avg_future_humidity - 50) / 30
    score = clamp(score, 0, 1)
    return score

def wind_score(hourly_dataframe):
    avg_wind = hourly_dataframe.tail(72) ['wind_speed_10m'].mean(skipna=True)
    score = 1 - (avg_wind / 30)
    score = clamp(score, 0, 1)
    return score

def check_frost(daily_dataframe):
    min_temp = daily_dataframe.iloc[12:16]['temperature_2m_min']
    if (min_temp <= 2).any():
        score = 0
    else:
        score = 1
    return score

def final_score(daily_dataframe, hourly_dataframe):
    water = water_balance_score(daily_dataframe, hourly_dataframe)
    temp = temp_score(daily_dataframe)
    wind = wind_score(hourly_dataframe)
    humidity = humidity_score(hourly_dataframe)
    frost = check_frost(daily_dataframe)

    conditions = (0.50 * temp) + (0.30 * humidity) + (0.20 * wind)
    final = water * frost * conditions * 100
    print(f"\nWater:    {water:.2f}")
    print(f"Temp:     {temp:.2f}")
    print(f"Humidity: {humidity:.2f}")
    print(f"Wind:     {wind:.2f}")
    print(f"Frost:    {frost}\n")
    print(f"Mushroom foraging condition: {final} / 100\n")
    return final

print("\nhttps://github.com/NezrKaan\nhttps://nezrkaan.com\n")

latitude, longitude = get_location()
daily_dataframe, hourly_dataframe = get_weather_data(latitude, longitude)
final_score(daily_dataframe, hourly_dataframe)
