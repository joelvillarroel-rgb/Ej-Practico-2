import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Inventario Monte Carlo", layout="wide")

# ----------------------
# Datos base
# ----------------------
demand_vals = np.array([40,50,60,70,80,90])
probs = np.array([0.10,0.20,0.30,0.25,0.10,0.05])
cum_probs = np.cumsum(probs)

# ----------------------
# Función utilidad
# ----------------------
def profit(Q, D, buy, sell, salvage, penalty):
    if D <= Q:
        return D*sell + (Q-D)*salvage - Q*buy
    else:
        return Q*sell - Q*buy - (D-Q)*penalty

# ----------------------
# Simulación
# ----------------------
def simulate(Q, days, seed, buy, sell, salvage, penalty):
    np.random.seed(seed)
    randoms = np.random.rand(days)

    demands = []
    profits = []
    shortage = 0
    excess = 0

    for r in randoms:
        for i, cp in enumerate(cum_probs):
            if r <= cp:
                D = demand_vals[i]
                break

        p = profit(Q, D, buy, sell, salvage, penalty)
        demands.append(D)
        profits.append(p)

        if D > Q:
            shortage += 1
        elif D < Q:
            excess += 1

    return pd.DataFrame({
        "Demanda": demands,
        "Utilidad": profits
    }), shortage, excess

# ----------------------
# Interfaz
# ----------------------
st.title("🛒 Simulación Inventario - Monte Carlo")

col1, col2 = st.columns(2)

with col1:
    buy = st.number_input("Precio compra", value=24)
    sell = st.number_input("Precio venta", value=33)
    salvage = st.number_input("Valor rescate", value=18)

with col2:
    penalty = st.number_input("Costo faltante", value=6)
    days = st.number_input("Días simulación", value=30)
    seed = st.number_input("Semilla", value=42)

policies = st.multiselect("Políticas Q", [50,60,70,80,90], default=[50,60,70,80,90])

# ----------------------
# Ejecución
# ----------------------
results = []

for Q in policies:
    df, shortage, excess = simulate(Q, int(days), int(seed), buy, sell, salvage, penalty)
    avg_profit = df["Utilidad"].mean()

    results.append({
        "Q": Q,
        "Utilidad Prom": avg_profit,
        "Frec Faltante": shortage/days,
        "Frec Excedente": excess/days
    })

results_df = pd.DataFrame(results)

st.subheader("📊 Resultados")
st.dataframe(results_df)

# Mejor política
best = results_df.loc[results_df["Utilidad Prom"].idxmax()]
st.success(f"Mejor política: Q={best['Q']}")

# ----------------------
# Gráficos
# ----------------------
fig1, ax1 = plt.subplots()
ax1.bar(results_df["Q"].astype(str), results_df["Utilidad Prom"])
ax1.set_title("Utilidad promedio")
st.pyplot(fig1)

fig2, ax2 = plt.subplots()
ax2.bar(results_df["Q"].astype(str), results_df["Frec Faltante"])
ax2.set_title("Frecuencia de faltantes")
st.pyplot(fig2)

# Evolución ejemplo
if len(policies) > 0:
    Q_sel = policies[0]
    df,_,_ = simulate(Q_sel, int(days), int(seed), buy, sell, salvage, penalty)

    fig3, ax3 = plt.subplots()
    ax3.plot(df["Utilidad"])
    ax3.set_title(f"Evolución utilidad Q={Q_sel}")
    st.pyplot(fig3)

# ----------------------
# Interpretación
# ----------------------
st.subheader("🧠 Interpretación")

st.write("La mejor política maximiza la utilidad esperada.")
st.write("Mayor Q reduce faltantes pero aumenta excedentes.")
st.write("Menor Q reduce excedentes pero aumenta riesgo de pérdida de ventas.")
