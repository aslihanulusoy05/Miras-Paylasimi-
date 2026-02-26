def miras_hesapla(toplam_miras, es_var, cocuklar, ebeveynler, kardesler, buyuk_ebeveynler):
    miras_dagilimi = {}
    kalan_miras = toplam_miras

    if toplam_miras <= 0:
        return {"Hata": "Miras pozitif olmalıdır."}

    # =========================
    # 1. ZÜMRE (Çocuklar ve Alt Soy)
    # =========================
    aktif_kollar = [c for c in cocuklar if c.get("sag") or c.get("alt_soy_sayisi", 0) > 0]

    if aktif_kollar:
        if es_var:
            es_pay = toplam_miras * 0.25
            miras_dagilimi["Eş"] = es_pay
            kalan_miras -= es_pay

        kol_basi = kalan_miras / len(aktif_kollar)

        for i, cocuk in enumerate(aktif_kollar):
            if cocuk.get("sag", False):
                miras_dagilimi[f"{i+1}. Çocuk"] = kol_basi
            else:
                # Çocuk ölü ama torunu var (Halefiyet)
                torun_sayisi = cocuk.get("alt_soy_sayisi", 0)
                torun_payi = kol_basi / torun_sayisi
                for t in range(torun_sayisi):
                    miras_dagilimi[f"{i+1}. Çocuktan Torun {t+1}"] = torun_payi
        return miras_dagilimi

    # =========================
    # 2. ZÜMRE (Anne, Baba ve Kardeşler)
    # =========================
    anne_sag = ebeveynler.get("anne_sag", False)
    baba_sag = ebeveynler.get("baba_sag", False)

    if anne_sag or baba_sag or kardesler > 0:
        if es_var:
            es_pay = toplam_miras * 0.5
            miras_dagilimi["Eş"] = es_pay
            kalan_miras -= es_pay

        # Anne ve babanın kök payları (yarı yarıya)
        ana_payi = kalan_miras / 2
        baba_payi = kalan_miras / 2

        # Anne tarafı: Sağ ise kendisine, değilse kardeşlere
        if anne_sag:
            miras_dagilimi["Anne"] = ana_payi
        elif kardesler > 0:
            pay = ana_payi / kardesler
            for i in range(kardesler):
                k_adi = f"Kardeş {i+1}"
                miras_dagilimi[k_adi] = miras_dagilimi.get(k_adi, 0) + pay

        # Baba tarafı: Sağ ise kendisine, değilse kardeşlere
        if baba_sag:
            miras_dagilimi["Baba"] = baba_payi
        elif kardesler > 0:
            pay = baba_payi / kardesler
            for i in range(kardesler):
                k_adi = f"Kardeş {i+1}"
                miras_dagilimi[k_adi] = miras_dagilimi.get(k_adi, 0) + pay

        if miras_dagilimi:
            return miras_dagilimi

    # =========================
    # 3. ZÜMRE (Büyük Ebeveynler ve Yan Soylar)
    # =========================
    anne_taraf_girdi = buyuk_ebeveynler.get("anne_taraf_sayisi", 0)
    baba_taraf_girdi = buyuk_ebeveynler.get("baba_taraf_sayisi", 0)

    if anne_taraf_girdi > 0 or baba_taraf_girdi > 0 or es_var:
        if es_var:
            # HUKUKİ KURAL (TMK 497): Eş sağ ise amca, hala, teyze, dayı miras alamaz.
            anne_sayi = min(anne_taraf_girdi, 2)
            baba_sayi = min(baba_taraf_girdi, 2)
            
            # Büyük ebeveynlerin hiçbiri sağ değilse miras eşe kalır
            if anne_sayi == 0 and baba_sayi == 0:
                miras_dagilimi["Eş"] = toplam_miras
                return miras_dagilimi
            
            es_pay = toplam_miras * 0.75
            miras_dagilimi["Eş"] = es_pay
            kalan_miras = toplam_miras - es_pay
        else:
            kalan_miras = toplam_miras
            anne_sayi = anne_taraf_girdi
            baba_sayi = baba_taraf_girdi

        anne_kolu = kalan_miras / 2
        baba_kolu = kalan_miras / 2

        if anne_sayi == 0:
            baba_kolu += anne_kolu
            anne_kolu = 0
        elif baba_sayi == 0:
            anne_kolu += baba_kolu
            baba_kolu = 0

        etiket = "Büyük Ebeveyn" if es_var else "Akraba"

        if anne_sayi > 0:
            pay = anne_kolu / anne_sayi
            for i in range(anne_sayi):
                miras_dagilimi[f"Anne Tarafı {etiket} {i+1}"] = pay

        if baba_sayi > 0:
            pay = baba_kolu / baba_sayi
            for i in range(baba_sayi):
                miras_dagilimi[f"Baba Tarafı {etiket} {i+1}"] = pay

        return miras_dagilimi

    # =========================
    # SON ÇARE: DEVLET
    # =========================
    miras_dagilimi["Devlet"] = toplam_miras
    return miras_dagilimi


def main():
    print("--- Miras Paylaşım Hesaplayıcı ---")
    try:
        toplam_miras = float(input("Toplam miras miktarını (TL) girin: "))
        if toplam_miras <= 0:
            print("Hata: Miras miktarı pozitif olmalıdır.")
            return

        es_var = input("Eş sağ mı? (E/H): ").strip().upper() == "E"

        # 1. Zümre Girişi
        cocuklar = []
        c_sayisi = int(input("Kaç çocuk kolu var (Ölenler dahil): "))
        for i in range(c_sayisi):
            sag = input(f"  {i+1}. çocuk sağ mı? (E/H): ").strip().upper() == "E"
            alt_soy = 0
            if not sag:
                alt_soy = int(input(f"    Ölen {i+1}. çocuğun kaç çocuğu (torun) var?: "))
            cocuklar.append({"sag": sag, "alt_soy_sayisi": max(0, alt_soy)})

        # 2. Zümre Girişi
        ebeveynler = {
            "anne_sag": input("Anne sağ mı? (E/H): ").strip().upper() == "E",
            "baba_sag": input("Baba sağ mı? (E/H): ").strip().upper() == "E"
        }
        kardes_sayisi = max(0, int(input("Kaç kardeş var?: ")))

        # 3. Zümre Girişi
        anne_taraf = max(0, int(input("Anne tarafı akraba sayısı (3. zümre): ")))
        baba_taraf = max(0, int(input("Baba tarafı akraba sayısı (3. zümre): ")))
        buyuk_ebeveynler = {"anne_taraf_sayisi": anne_taraf, "baba_taraf_sayisi": baba_taraf}

        sonuc = miras_hesapla(toplam_miras, es_var, cocuklar, ebeveynler, kardes_sayisi, buyuk_ebeveynler)

        print("\n--- MİRAS DAĞILIM SONUCU ---")
        for kisi, pay in sonuc.items():
            print(f"{kisi:25}: {pay:15,.2f} TL")

    except ValueError:
        print("Hata: Lütfen geçerli bir sayısal değer giriniz!")


if __name__ == "__main__":
    main()