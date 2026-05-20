import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
from docx import Document
from send_mail import send_email


def parse_docx(path: str) -> list[dict]:
    """input.docx'taki tabloyu okuyup kisi listesi dondurur."""
    doc = Document(path)
    kişiler = []
    görülen_emailler = set()

    for table in doc.tables:
        for i, row in enumerate(table.rows):
            if i == 0:
                continue  # başlık satırını atla
            hücreler = [c.text.strip() for c in row.cells]
            if len(hücreler) < 3:
                continue
            isim, email, not_ = hücreler[0], hücreler[1], hücreler[2]

            if not email:
                print(f"  ⚠  '{isim}' için email yok — atlandı")
                continue
            if email in görülen_emailler:
                print(f"  ⚠  '{email}' zaten listede — tekrar atlandı")
                continue

            görülen_emailler.add(email)
            kişiler.append({"isim": isim, "email": email, "not": not_})

    return kişiler


def mail_oluştur(kişi: dict) -> dict:
    """Kişi için profesyonel mail taslağı üretir."""
    isim = kişi["isim"]
    not_ = kişi["not"]

    gövde = (
        f"Merhaba {isim},\n\n"
        f"{not_}\n\n"
        "Konuyla ilgili herhangi bir sorunuz olması durumunda benimle iletişime geçmekten çekinmeyin.\n\n"
        "İyi çalışmalar."
    )

    return {
        "to": kişi["email"],
        "subject": "Bilgilendirme",
        "body": gövde,
    }


def main():
    print("=" * 60)
    print("  WORD DOKÜMAN ANALİZ & E-POSTA OTOMASYON AGENTI")
    print("=" * 60)

    # 1. Dosyayı oku ve parse et
    print("\n📂 input.docx okunuyor...\n")
    kişiler = parse_docx("input.docx")

    if not kişiler:
        print("❌ Geçerli kişi bulunamadı. input.docx tablosunu kontrol edin.")
        sys.exit(1)

    # 2. Mail taslaklarını üret
    taslaklar = [mail_oluştur(k) for k in kişiler]

    # 3. Tüm kişileri ve taslaklarını göster
    print(f"\n✅ {len(taslaklar)} kişi bulundu. Mail taslakları:\n")
    print("=" * 60)

    for idx, (kişi, taslak) in enumerate(zip(kişiler, taslaklar), 1):
        print(f"\n📧 [{idx}/{len(taslaklar)}] → {kişi['email']}")
        print(f"  Konu  : {taslak['subject']}")
        print(f"  İçerik:")
        for satır in taslak["body"].split("\n"):
            print(f"    {satır}")
        print("-" * 60)

    # 4. Kullanıcıdan onay al
    print(f"\n👉 Yukarıdaki {len(taslaklar)} maili göndermemi ister misin? (evet / hayır): ", end="")
    cevap = input().strip().lower()

    if cevap != "evet":
        print("\n🚫 Gönderim iptal edildi. Hiçbir mail gönderilmedi.")
        sys.exit(0)

    # 5. Mailleri gönder
    print(f"\n📤 Mailler gönderiliyor...\n")
    başarılı = 0
    başarısız = 0

    for taslak in taslaklar:
        try:
            send_email(taslak["to"], taslak["subject"], taslak["body"])
            başarılı += 1
        except Exception as e:
            print(f"  ❌ Hata → {taslak['to']}: {e}")
            başarısız += 1

    print(f"\n✅ Tamamlandı: {başarılı} gönderildi, {başarısız} başarısız.")


if __name__ == "__main__":
    main()
