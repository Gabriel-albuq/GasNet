def run_model(caminho_arquivo, modelo_path, scaler_path, data_min, data_max, ganho, considerar_ganho):
    import pandas as pd
    import numpy as np
    import matplotlib.pyplot as plt
    import joblib
    from tensorflow.keras.models import load_model

    modelo = load_model(modelo_path)
    scaler = joblib.load(scaler_path)

    # Ler os novos dados
    df = pd.read_excel(caminho_arquivo)

    # Guardar as colunas que não serão normalizadas
    colunas_fixas = ['Data', 'Producao', 'QDP', 'Multa']

    # Selecionar colunas a serem escaladas
    cols_to_scale = df.drop(columns=colunas_fixas).columns

    # Aplicar scaler
    dados_escalados = scaler.transform(df[cols_to_scale])

    # Recombinar com colunas fixas
    dados_final = pd.concat([
        pd.DataFrame(dados_escalados, columns=cols_to_scale),
        df[colunas_fixas].reset_index(drop=True)
    ], axis=1)

    # Fazer previsão
    X_novo_modelo = dados_final.drop(columns=colunas_fixas)
    y_pred = modelo.predict(X_novo_modelo)

    # Aplicar ganho
    y_pred_com_ganho = y_pred * ganho

    # Adicionar ao DataFrame
    df['QDP Modelo'] = y_pred_com_ganho
    df['Perc.'] = df['Consumo (m³)'] / df['QDP Modelo']
    df['Multa Modelo'] = np.where(
        df['Perc.'] > 1.05,
        0.5 * (df['Consumo (m³)'] - (1.05 * df['QDP Modelo'])),
        np.where(
            df['Perc.'] < 0.9,
            0.3 * ((0.9 * df['QDP Modelo']) - df['Consumo (m³)']),
            0
        )
    )

    # Plotar gráfico
    df = df.sort_values(by='Data')
    plt.figure(figsize=(16, 6))

    # Gráfico
    plt.plot(df['Data'], df['Consumo (m³)'], label='Consumo (m³)', color='gray', marker='o')
    plt.plot(df['Data'], df['QDP Modelo'], label='QDP Modelo', color='green', marker='o')

    # Limites de tolerância
    plt.fill_between(df['Data'], df['QDP Modelo'] * 0.90, df['QDP Modelo'] * 1.05,
                     color='green', alpha=0.2)

    # Marcar onde houve multa
    plt.scatter(df.loc[df['Multa Modelo'] > 0, 'Data'],
                df.loc[df['Multa Modelo'] > 0, 'Consumo (m³)'],
                color='red', label='Multa > 0', zorder=5)

    plt.title(f'Previsão com Ganho de {ganho}x')
    plt.xlabel('Data')
    plt.ylabel('Consumo e Previsão')
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.show()

    return df


if __name__ == "__main__":
    caminho_arquivo = r'/home/mdb/ProjetosPython/GasNet/data/inputs/Dados/Treino/DadosTreinoJGU.xlsx'
    modelo = r'/home/mdb/ProjetosPython/GasNet/data/outputs/2025-04-11-12-46-33.h5/model_r2.h5'
    scaler = r'/home/mdb/ProjetosPython/GasNet/data/outputs/2025-04-11-12-46-33.h5/JGU-scaler.pkl'
    data_min = r'01/01/2025'
    data_max = r'31/12/2025'
    ganho = r'1'
    considerar_ganho = r'True'
    df = run_model(caminho_arquivo, modelo, scaler, data_min, data_max, ganho, considerar_ganho)
    print(df)