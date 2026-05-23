import pandas as pd

def generate_notifications(df_today, df_historical):
    notifications = []
    
    # 1. Green Hour Opportunity
    try:
        if df_today is not None and not df_today.empty and df_historical is not None and not df_historical.empty:
            # Find today's greenest hour
            best_today_row = df_today.loc[df_today['Yenilenebilir_Oran'].idxmax()]
            best_hour = best_today_row['Saat']
            today_pct = best_today_row['Yenilenebilir_Oran']
            
            # Find the average for that hour
            hist_row = df_historical[df_historical['Saat'] == best_hour]
            if not hist_row.empty:
                avg_pct = hist_row.iloc[0]['Yenilenebilir_Oran']
            else:
                avg_pct = 45.0
                
            if today_pct >= avg_pct:
                notifications.append({
                    "type": "success",
                    "emoji": "🟢",
                    "title": "Yeşil Şarj Fırsatı",
                    "message": f"Bugün saat <b>{best_hour}</b> aralığında yenilenebilir enerji oranı <b>%{today_pct:.0f}</b> ile son 7 günün ortalamasından (%{avg_pct:.0f}) daha temiz! Cihazlarınızı bu saate planlayarak ekstra yeşil puan kazanabilirsiniz."
                })
            else:
                notifications.append({
                    "type": "info",
                    "emoji": "🌱",
                    "title": "En Temiz Saat Önerisi",
                    "message": f"Bugün için en temiz elektrik saat <b>{best_hour}</b> aralığında (%{today_pct:.0f} yenilenebilir) olacaktır. Cihazlarınızı bu saate planlayarak şebekeyi destekleyebilirsiniz."
                })
    except Exception as e:
        print(f"Hata - Yeşil Bildirim Oluşturma: {e}")
        
    # 2. Peak Price Warning
    try:
        if df_today is not None and not df_today.empty:
            # Find today's highest price hour
            peak_row = df_today.loc[df_today['Fiyat (TL/MWh)'].idxmax()]
            peak_hour = peak_row['Saat']
            peak_price = peak_row['Fiyat (TL/MWh)']
            
            notifications.append({
                "type": "warning",
                "emoji": "🔴",
                "title": "Yüksek Maliyet Uyarısı",
                "message": f"Bugün saat <b>{peak_hour}</b> arası elektrik maliyetleri (<b>{peak_price:.0f} TL/MWh</b>) puant talep nedeniyle zirveye ulaşıyor. Faturanızın şişmesini önlemek için yüksek güç tüketen cihazları bu aralıkta çalıştırmaktan kaçının."
            })
    except Exception as e:
        print(f"Hata - Fiyat Bildirim Oluşturma: {e}")
        
    # 3. Reward Reminder
    notifications.append({
        "type": "reward",
        "emoji": "🏆",
        "title": "Ödül Hedefinize Az Kaldı!",
        "message": "<b>Ücretsiz Kahve</b> veya Getir'den <b>₺50 İndirim</b> kazanmak için yeşil zamanlama onaylarını tamamlayıp puanlarınızı biriktirmeye devam edin!"
    })
    
    return notifications
