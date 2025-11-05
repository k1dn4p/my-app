import pandas as pd
import openpyxl
XLSX = pd.read_excel("./QQQ.xlsx")
Data = XLSX[['Adj Close', 'Volume']]
Data


import yfinance as yf
import pandas as pd

# QQQ 데이터 다운로드 - 과거 10년치
qqq = yf.download("QQQ", period="10y")
qqq=Data.rename(columns={"Adj Close" : "Close"})
# 수동 다운로드
# qqq = qqq[['Close', 'Volume']].dropna()

# 이동 윈도우 기반 feature 생성 (lookback: 10일)
n = 10
features = []
for i in range(n):
    shifted = qqq[['Close', 'Volume']].shift(i)
    shifted.columns = [f'Close_t-{i}', f'Volume_t-{i}']
    features.append(shifted)
X = pd.concat(features[::-1], axis=1).dropna()

# 피처 합치기
data = pd.concat(features[::-1], axis=1).dropna()

# 레이블(Y): 다음 날 수익률 (Close_t+1 / Close_t - 1)
data['Y'] = qqq['Close'].shift(-1) / qqq['Close'] - 1
data = data.dropna()



import yfinance as yf
import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import train_test_split
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense
from tensorflow.keras.optimizers import Adam
import matplotlib.pyplot as plt
import tensorflow

# 1. 데이터 수집
qqq = yf.download("QQQ", period="10y")[['Close', 'Volume']].dropna()

# 2. 피처 생성 (과거 10일)
n = 10
features = [qqq[['Close', 'Volume']].shift(i).rename(columns={
    'Close': f'Close_t-{i}', 'Volume': f'Volume_t-{i}'
}) for i in range(n)]

data = pd.concat(features[::-1], axis=1).dropna()
data['Y'] = qqq['Close'].shift(-1) / qqq['Close'] - 1
data = data.dropna()

# 3. 정규화 및 시퀀스 형식 변환
X = data.drop(columns=['Y']).values
y = data['Y'].values.reshape(-1, 1)

scaler_X = MinMaxScaler()
scaler_y = MinMaxScaler()

X_scaled = scaler_X.fit_transform(X)
y_scaled = scaler_y.fit_transform(y)

X_seq = X_scaled.reshape(-1, 10, 2)

# 4. 훈련/검증 데이터 분할
X_train, X_test, y_train, y_test = train_test_split(X_seq, y_scaled, test_size=0.2, shuffle=False)

# 5. 모델 정의 및 학습
model = Sequential()
model.add(LSTM(50, activation='tanh', input_shape=(10, 2)))
model.add(Dense(1))
model.compile(optimizer=Adam(learning_rate=0.001), loss='mse')

model.fit(X_train, y_train, epochs=20, batch_size=32, validation_data=(X_test, y_test))

# 6. 예측 및 복원
y_pred_scaled = model.predict(X_test)
y_pred = scaler_y.inverse_transform(y_pred_scaled)
y_test_real = scaler_y.inverse_transform(y_test)

# 7. 결과 시각화
plt.plot(y_test_real, label='Actual')
plt.plot(y_pred, label='Predicted')
plt.legend()
plt.title('LSTM 투자 비중 예측 (수익률 기반)')
plt.show()