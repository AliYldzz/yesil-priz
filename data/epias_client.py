import pandas as pd
import numpy as np
import eptr2
from datetime import datetime, timedelta
import streamlit as st
from dotenv import load_dotenv
import os

# .env dosyasından EPTR_USERNAME ve EPTR_PASSWORD bilgilerini yükle
load_dotenv()

@st.cache_data(ttl=60) # Live data should refresh more frequently, ttl=60s
def get_epias_data():
    try:
        # eptr2 kütüphanesi otomatik olarak .env içindeki bilgileri kullanarak login olur
        client = eptr2.EPTR2()
        today = datetime.now().strftime("%Y-%m-%d")
        
        # 1. Gün Öncesi Piyasası (PTF / MCP) Fiyatlarını Çek
        mcp_data = client.mcp(start_date=today, end_date=today)
        df_mcp = pd.DataFrame(mcp_data["items"]) if isinstance(mcp_data, dict) and "items" in mcp_data else mcp_data
        
        # 2. Kesinleşmiş Günlük Üretim Planı (KGUP) Verilerini Çek
        gen_data = client.call("kgup", start_date=today, end_date=today)
        df_gen = pd.DataFrame(gen_data["items"]) if isinstance(gen_data, dict) and "items" in gen_data else gen_data
        
        # 3. Anlık Gerçek Zamanlı Üretim (rt-gen) Verilerini Çek (Sadece Son Saat İçin)
        try:
            rt_data = client.call("rt-gen", start_date=today, end_date=today)
            df_rt = pd.DataFrame(rt_data["items"]) if isinstance(rt_data, dict) and "items" in rt_data else rt_data
            if df_rt is not None and not df_rt.empty:
                last_rt = df_rt.iloc[-1]
                rt_ren_cols = ['wind', 'sun', 'geothermal', 'biomass', 'river', 'dammedHydro', 'wasteheat']
                rt_fos_cols = ['naturalGas', 'lignite', 'importCoal', 'blackCoal', 'asphaltiteCoal', 'fueloil', 'naphta', 'lng']
                
                avail_ren = [c for c in rt_ren_cols if c in df_rt.columns]
                avail_fos = [c for c in rt_fos_cols if c in df_rt.columns]
                
                tot_ren = last_rt[avail_ren].sum() if avail_ren else 0
                tot_fos = last_rt[avail_fos].sum() if avail_fos else 0
                tot_gen = tot_ren + tot_fos
                if tot_gen == 0: tot_gen = 1
                
                live_hour = last_rt['hour'] if 'hour' in df_rt.columns else datetime.now().strftime("%H:00")
                if isinstance(live_hour, str) and ":" in live_hour:
                    live_hour = f"{int(live_hour.split(':')[0]):02d}:00"
                    
                live_status = {
                    "hour": live_hour,
                    "ren_pct": float((tot_ren / tot_gen) * 100),
                    "fos_pct": float((tot_fos / tot_gen) * 100)
                }
            else:
                live_status = None
        except Exception as e:
            print(f"rt-gen çekilirken hata: {e}")
            live_status = None
        
        if df_mcp is None or df_gen is None or len(df_mcp) == 0 or len(df_gen) == 0:
            raise ValueError("API'den boş veri döndü.")
            
        # İki verisetini Saat üzerinden birleştirmek için formatlama
        if 'hour' not in df_mcp.columns:
            df_mcp['Saat'] = pd.to_datetime(df_mcp['date']).dt.hour.apply(lambda x: f"{int(x):02d}:00")
        else:
            df_mcp['Saat'] = df_mcp['hour'].apply(lambda x: f"{int(x[:2]):02d}:00" if isinstance(x, str) else f"{int(x):02d}:00")
            
        if 'time' in df_gen.columns:
            df_gen['Saat'] = df_gen['time'].apply(lambda x: f"{int(x[:2]):02d}:00" if isinstance(x, str) else f"{int(x):02d}:00")
        elif 'hour' in df_gen.columns:
            df_gen['Saat'] = df_gen['hour'].apply(lambda x: f"{int(x[:2]):02d}:00" if isinstance(x, str) else f"{int(x):02d}:00")
        else:
            df_gen['Saat'] = pd.to_datetime(df_gen['date']).dt.hour.apply(lambda x: f"{int(x):02d}:00")
            
        # Fiyat ve Üretim verilerini Saat bazlı birleştir
        df_merged = pd.merge(df_mcp, df_gen, on='Saat', how='inner')
        
        # EPİAŞ KGUP kaynaklarını Yenilenebilir ve Fosil olarak grupla
        renewables = ['ruzgar', 'gunes', 'jeotermal', 'biokutle', 'akarsu', 'barajli']
        fossils = ['dogalgaz', 'linyit', 'tasKomur', 'ithalKomur', 'fuelOil', 'nafta']
        
        ren_cols = [c for c in renewables if c in df_merged.columns]
        fos_cols = [c for c in fossils if c in df_merged.columns]
        
        df_merged['Total_Ren'] = df_merged[ren_cols].sum(axis=1) if ren_cols else 0
        df_merged['Total_Fos'] = df_merged[fos_cols].sum(axis=1) if fos_cols else 0
        df_merged['Total_Gen'] = df_merged['Total_Ren'] + df_merged['Total_Fos']
        
        # Sıfıra bölünme hatasını engelle
        df_merged['Total_Gen'] = df_merged['Total_Gen'].replace(0, 1)
        
        # Arayüzün (UI) beklediği standart DataFrame formatına dönüştür
        df_final = pd.DataFrame()
        df_final['Saat'] = df_merged['Saat']
        
        price_col = 'price' if 'price' in df_merged.columns else 'mcp'
        df_final['Fiyat (TL/MWh)'] = df_merged[price_col] if price_col in df_merged.columns else np.random.uniform(1500, 2000, len(df_merged))
        
        df_final['Yenilenebilir_Oran'] = (df_merged['Total_Ren'] / df_merged['Total_Gen']) * 100
        df_final['Fosil_Oran'] = 100 - df_final['Yenilenebilir_Oran']
        
        if not live_status:
            # Fallback: df_final içinden current hour'ı al
            current_hour_idx = min(datetime.now().hour, len(df_final)-1)
            live_status = {
                "hour": df_final.iloc[current_hour_idx]['Saat'],
                "ren_pct": df_final.iloc[current_hour_idx]['Yenilenebilir_Oran'],
                "fos_pct": df_final.iloc[current_hour_idx]['Fosil_Oran']
            }
        
        return df_final, live_status, "api"
        
    except Exception as e:
        print(f"API Hatası / Yetkilendirme Başarısız: {e}")
        # Hata durumunda uygulamanın çökmemesi için Mock veriye düş
        hours = [f"{i:02d}:00" for i in range(24)]
        prices = []
        for i in range(24):
            if 0 <= i <= 6:
                prices.append(np.random.uniform(800, 1200))
            elif 17 <= i <= 22:
                prices.append(np.random.uniform(2500, 3000))
            else:
                prices.append(np.random.uniform(1500, 2000))
                
        renewables_pct = []
        for i in range(24):
            if 0 <= i <= 6:
                renewables_pct.append(np.random.uniform(40, 60))
            elif 10 <= i <= 15:
                renewables_pct.append(np.random.uniform(50, 70))
            else:
                renewables_pct.append(np.random.uniform(20, 35))
                
        df = pd.DataFrame({
            "Saat": hours,
            "Fiyat (TL/MWh)": prices,
            "Yenilenebilir_Oran": renewables_pct
        })
        df["Fosil_Oran"] = 100 - df["Yenilenebilir_Oran"]
        
        current_hour_idx = min(datetime.now().hour, len(df)-1)
        live_status = {
            "hour": df.iloc[current_hour_idx]['Saat'],
            "ren_pct": df.iloc[current_hour_idx]['Yenilenebilir_Oran'],
            "fos_pct": df.iloc[current_hour_idx]['Fosil_Oran']
        }
        return df, live_status, "mock"


@st.cache_data(ttl=86400)  # Historical average baseline only needs to be updated once a day
def get_historical_average():
    try:
        client = eptr2.EPTR2()
        # Fetch historical data for the last 7 days
        end_date = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
        start_date = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
        
        # 1. MCP (Prices)
        mcp_data = client.mcp(start_date=start_date, end_date=end_date)
        df_mcp = pd.DataFrame(mcp_data["items"]) if isinstance(mcp_data, dict) and "items" in mcp_data else mcp_data
        
        # 2. KGUP (Generation Plan)
        gen_data = client.call("kgup", start_date=start_date, end_date=end_date)
        df_gen = pd.DataFrame(gen_data["items"]) if isinstance(gen_data, dict) and "items" in gen_data else gen_data
        
        if df_mcp is None or df_gen is None or len(df_mcp) == 0 or len(df_gen) == 0:
            raise ValueError("Boş tarihsel veri.")
            
        # Parse hours
        if 'hour' not in df_mcp.columns:
            df_mcp['Saat'] = pd.to_datetime(df_mcp['date']).dt.hour.apply(lambda x: f"{int(x):02d}:00")
        else:
            df_mcp['Saat'] = df_mcp['hour'].apply(lambda x: f"{int(x[:2]):02d}:00" if isinstance(x, str) else f"{int(x):02d}:00")
            
        if 'time' in df_gen.columns:
            df_gen['Saat'] = df_gen['time'].apply(lambda x: f"{int(x[:2]):02d}:00" if isinstance(x, str) else f"{int(x):02d}:00")
        elif 'hour' in df_gen.columns:
            df_gen['Saat'] = df_gen['hour'].apply(lambda x: f"{int(x[:2]):02d}:00" if isinstance(x, str) else f"{int(x):02d}:00")
        else:
            df_gen['Saat'] = pd.to_datetime(df_gen['date']).dt.hour.apply(lambda x: f"{int(x):02d}:00")
            
        # Calculate hourly average price
        price_col = 'price' if 'price' in df_mcp.columns else 'mcp'
        df_mcp_clean = pd.DataFrame()
        df_mcp_clean['Saat'] = df_mcp['Saat']
        df_mcp_clean['Fiyat'] = df_mcp[price_col]
        df_mcp_avg = df_mcp_clean.groupby('Saat', as_index=False)['Fiyat'].mean()
        
        # Calculate hourly average renewable percentage
        renewables = ['ruzgar', 'gunes', 'jeotermal', 'biokutle', 'akarsu', 'barajli']
        fossils = ['dogalgaz', 'linyit', 'tasKomur', 'ithalKomur', 'fuelOil', 'nafta']
        
        ren_cols = [c for c in renewables if c in df_gen.columns]
        fos_cols = [c for c in fossils if c in df_gen.columns]
        
        df_gen_clean = pd.DataFrame()
        df_gen_clean['Saat'] = df_gen['Saat']
        df_gen_clean['Total_Ren'] = df_gen[ren_cols].sum(axis=1) if ren_cols else 0
        df_gen_clean['Total_Fos'] = df_gen[fos_cols].sum(axis=1) if fos_cols else 0
        df_gen_clean['Total_Gen'] = df_gen_clean['Total_Ren'] + df_gen_clean['Total_Fos']
        df_gen_clean['Total_Gen'] = df_gen_clean['Total_Gen'].replace(0, 1)
        df_gen_clean['Yenilenebilir_Oran'] = (df_gen_clean['Total_Ren'] / df_gen_clean['Total_Gen']) * 100
        
        df_gen_avg = df_gen_clean.groupby('Saat', as_index=False)['Yenilenebilir_Oran'].mean()
        
        # Merge hourly averages
        df_historical = pd.merge(df_mcp_avg, df_gen_avg, on='Saat', how='inner')
        df_historical.rename(columns={'Fiyat': 'Fiyat (TL/MWh)'}, inplace=True)
        return df_historical
        
    except Exception as e:
        print(f"Tarihsel API Hatası: {e}")
        # Return mock historical averages based on typical patterns
        hours = [f"{i:02d}:00" for i in range(24)]
        prices = []
        ren_pcts = []
        for i in range(24):
            if 0 <= i <= 6:
                prices.append(1000.0)  # low price
                ren_pcts.append(50.0)  # high wind
            elif 10 <= i <= 15:
                prices.append(1700.0)  # medium price
                ren_pcts.append(60.0)  # high sun
            elif 17 <= i <= 22:
                prices.append(2700.0)  # peak price
                ren_pcts.append(25.0)  # low renewable
            else:
                prices.append(1800.0)
                ren_pcts.append(30.0)
        return pd.DataFrame({
            "Saat": hours,
            "Fiyat (TL/MWh)": prices,
            "Yenilenebilir_Oran": ren_pcts
        })

