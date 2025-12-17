import os
import comparison

def run_demo():
    print("--- NLP Projesi Test Demosu ---")
    
    # 1. Örnek Sözleşme Dosyaları Oluşturma
    contract_1_text = """
1. CONFIDENTIALITY
The Receiving Party shall keep the Confidential Information strictly confidential and shall not disclose it to any third party wihout prior written consent.

2. TERMINATION
This Agreement may be terminated by either party upon giving thirty (30) days written notice to the other party.

3. APPLICABLE LAW
This Agreement shall be governed by and construed in accordance with the laws of the State of New York.
"""

    contract_2_text = """
1. CONFIDENTIALITY
The Receiving Party agrees not to disclose any Confidential Information to third parties.

2. TERMINATION
This Agreement expires automatically after one year.

3. FORCE MAJEURE
Neither party shall be liable for any failure to perform due to causes beyond its reasonable control.
"""

    print("[+] Örnek sözleşme dosyaları oluşturuluyor...")
    with open("demo_sozlesme_A.txt", "w", encoding="utf-8") as f:
        f.write(contract_1_text.strip())
    
    with open("demo_sozlesme_B.txt", "w", encoding="utf-8") as f:
        f.write(contract_2_text.strip())
        
    print("   - demo_sozlesme_A.txt oluşturuldu.")
    print("   - demo_sozlesme_B.txt oluşturuldu.")

    # 2. Analiz ve Karşılaştırma
    print("\n[+] Sözleşmeler analiz ediliyor ve karşılaştırılıyor...")
    try:
        # comparison.compare_documents fonksiyonunu kullanıyoruz
        # Bu fonksiyon arka planda parser.py ve inference.py kullanıyor
        report = comparison.compare_documents("demo_sozlesme_A.txt", "demo_sozlesme_B.txt")
        
        print("\n--- SONUÇ RAPORU ---")
        summary = report["summary"]
        print(f"Sözleşme A Toplam Madde Sayısı: {summary['total_clauses_a']}")
        print(f"Sözleşme B Toplam Madde Sayısı: {summary['total_clauses_b']}")
        
        print(f"\nOrtak Bulunan Madde Türleri: {summary['common_labels']}")
        print(f"Sadece A'da Olanlar: {summary['unique_labels_a']}")
        print(f"Sadece B'de Olanlar: {summary['unique_labels_b']}")
        
        print("\nDetaylar (comparison_result.json dosyasına da bakabilirsiniz):")
        # Kısa bir önizleme
        for label, content in report["details"].items():
            print(f"\n[Konu: {label}]")
            print(f"  A Sözleşmesi: {content['doc_a']}")
            print(f"  B Sözleşmesi: {content['doc_b']}")
            
    except Exception as e:
        print(f"\n[!] HATA: Analiz sırasında bir sorun oluştu.")
        print(f"Hata detayı: {e}")
        print("\nOlası sebepler:")
        print("- Model dosyaları eksik olabilir.")
        print("- PyTorch/Transformers versiyon uyuşmazlığı olabilir.")

    # Temizlik (İsteğe bağlı, şimdilik dosyalar kalsın ki kullanıcı inceleyebilsin)
    print("\n[+] Test tamamlandı.")

if __name__ == "__main__":
    run_demo()
