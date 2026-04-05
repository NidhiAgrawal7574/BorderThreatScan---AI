import pandas as pd
import numpy as np

np.random.seed(42)
n = 1200

time_of_day       = np.random.randint(0, 24, n)
group_size        = np.random.randint(1, 30, n)
movement_speed    = np.round(np.random.uniform(0.5, 15.0, n), 2)
crossing_freq     = np.random.randint(1, 20, n)
weather           = np.random.choice(['clear','foggy','rainy','stormy'], n)
zone              = np.random.choice(['Zone_A','Zone_B','Zone_C','Zone_D'], n)
carrying_equip    = np.random.choice([0, 1], n, p=[0.7, 0.3])
prior_incidents   = np.random.randint(0, 10, n)

weather_map = {'clear':0,'foggy':1,'rainy':2,'stormy':3}
zone_map    = {'Zone_A':1,'Zone_B':2,'Zone_C':3,'Zone_D':4}

w_num    = np.array([weather_map[x] for x in weather])
z_num    = np.array([zone_map[x]    for x in zone])
is_night = ((time_of_day >= 22) | (time_of_day <= 5)).astype(int)

risk = (
    group_size      * 1.2  +
    movement_speed  * 1.0  +
    crossing_freq   * 1.0  +
    w_num           * 2.0  +
    carrying_equip  * 6.0  +
    prior_incidents * 1.5  +
    is_night        * 5.0  +
    z_num           * 1.0
)

def label(s):
    if s >= 60:   return 'HIGH'
    elif s >= 35: return 'MEDIUM'
    else:         return 'LOW'

df = pd.DataFrame({
    'time_of_day':        time_of_day,
    'group_size':         group_size,
    'movement_speed':     movement_speed,
    'crossing_frequency': crossing_freq,
    'weather_condition':  weather,
    'location_zone':      zone,
    'carrying_equipment': carrying_equip,
    'prior_incidents':    prior_incidents,
    'threat_label':       [label(s) for s in risk]
})

df.to_csv('border_data.csv', index=False)
print("✅ Dataset created!")
print(df['threat_label'].value_counts())