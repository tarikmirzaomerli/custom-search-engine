# Tarık Search Engine

Bilgi Getirimi (Information Retrieval - IR) ve arama motorlarının temel çalışma prensiplerini öğrenmek amacıyla geliştirilmiş bir **öğrenci projesidir**. 

Hazır arama kütüphaneleri (Elasticsearch, Apache Lucene, Solr vb.) kullanılmadan; metin işleme, indeksleme, boolean/öbek arama, klasik ve semantik sıralama algoritmaları sıfırdan **Python** ve **React / TypeScript** ile yazılmıştır.

🔗 **Canlı Demo:** [https://custom-search-engine-5w7w.onrender.com](https://custom-search-engine-5w7w.onrender.com)

---

## 📌 Projenin Amacı ve Kapsamı

Bu projenin temel hedefleri:
1. Ters Dizin (Inverted Index) ve pozisyonel postings listelerinin veri yapıları seviyesinde nasıl çalıştığını anlamak.
2. Klasik bilgi getirimi algoritmaları (TF-IDF, Okapi BM25) ile modern yoğun vektör (Dense Vector Semantic Search) yaklaşımlarını birleştirmek (Hybrid Search).
3. Sıralama kalitesini standart IR metrikleri (P@K, MRR, MAP, NDCG@K) ile bilimsel olarak ölçmek ve optimize etmek.
4. FastAPI ve React kullanarak hafif, anlaşılır ve uçtan uca çalışan bir web arama motoru ortaya koymak.

---

## 🚀 Temel Özellikler

### 1. Metin İşleme ve İndeksleme (Text Pipeline & Inverted Index)
- **Özel Tokenizer:** Türkçe karakter ve Unicode uyumlu, noktalama temizleyen ve token pozisyonlarını saklayan regex tabanlı tokenizer.
- **Inverted Index:** Doküman frekansı ($DF$), terim frekansı ($TF$) ve kesin kelime pozisyonlarını tutan pozisyonel ters dizin mimarisi.

### 2. Arama ve Sorgu İşleme
- **Boolean ve Öbek Arama:** `AND`, `OR`, `NOT` mantıksal operatörlerini ve parantezli ifadeleri ayrıştıran AST ayrıştırıcı (Recursive Descent Parser). Tam eşleşme sağlayan çift tırnaklı öbek arama (`"binary search"`).
- **Sorgu Anlama (Query Understanding):** Sorgunun amacını tespit eden (tanım, karşılaştırma, kavramsal vb.) ve zayıf sorgularda kullanıcıyı bilgilendiren kural tabanlı analiz katmanı.
- **Otomatik Tamamlama (Suggestions):** Başlıklar ve terimler üzerinden CPU üzerinde hızlı çalışan prefix tamamlama servisi (`/api/suggestions`).

### 3. Sıralama Stratejileri (Ranking Strategies)
Sistem içinde farklı sıralama yöntemleri karşılaştırmalı olarak seçilebilir:
- **Baseline:** Basit terim frekansı toplamı ($\sum TF$).
- **TF-IDF:** Logaritmik düzeltmeli terim ağırlıklandırma.
- **Okapi BM25:** Doküman uzunluğu normalizasyonu ve doygunluk parametreli ($k_1, b$) endüstri standardı sıralayıcı.
- **BM25 + Boost:** Başlık ve kategori alanlarına ek ağırlık veren metadata destekli sıralama.
- **Semantik Arama (Semantic - Üretim Varsayılanı):** `sentence-transformers/all-MiniLM-L6-v2` modeli kullanılarak yerel CPU üzerinde 384 boyutlu vektörlerle kosinüs benzerliği araması.
- **Semantik Hibrit (Semantic Hybrid):** Sözcüksel (BM25) ve vektörel sinyallerin Min-Max normalizasyonu ile birleştirildiği hibrit sıralama.
- **Quality Adaptive Ranker:** Sorgu türüne göre ağırlıkları dinamik ayarlayan uyarlanabilir sıralayıcı.

### 4. Sonuç Açıklanabilirliği (Explainability)
- Her arama sonucunun altında *"Bu sonuç neden çıktı?"* paneli yer alır.
- BM25 puanı, semantik benzerlik oranı, başlık eşleşmesi ve eşleşen terimler şeffaf olarak gösterilir.

### 5. Ölçüm ve Değerlendirme (IR Evaluation)
- 301 dokümanlık Bilgisayar Bilimleri (CS) veri seti.
- 85 adet etiketli test sorgusu ve $0..3$ ölçekli alaka düzeyi değerlendirmeleri.
- **P@K**, **Recall@K**, **MRR** (Mean Reciprocal Rank), **MAP** (Mean Average Precision) ve **NDCG@K** metrikleriyle otomatik başarım raporlaması.

---

## 🛠️ Kullanılan Teknolojiler

- **Backend:** Python 3.11, FastAPI, Uvicorn, Pydantic
- **Vektör & ML:** SentenceTransformers (`all-MiniLM-L6-v2`), PyTorch (CPU-only), NumPy, Scikit-learn
- **Frontend:** React 19, TypeScript, Vite, Vanilla CSS
- **Test:** Pytest (218 backend testi), Vitest & React Testing Library (16 frontend testi)
- **Sunucu & DevOps:** Docker (Multi-stage build), Nginx, Render Free Web Service, GitHub Actions CI/CD

---

## 💻 Yerel Geliştirme (Local Setup)

### Gereksinimler
- Python 3.11+
- Node.js 20+

### 1. Backend Kurulumu
```bash
# Depoyu klonlayın
git clone https://github.com/tarikmirzaomerli/custom-search-engine.git
cd custom-search-engine

# Python sanal ortamı oluşturun ve aktif edin
python -m venv .venv
.\.venv\Scripts\activate   # Linux/macOS için: source .venv/bin/activate

# Bağımlılıkları yükleyin
pip install -e .

# Backend testlerini çalıştırın (218 test)
pytest -v

# API sunucusunu başlatın (http://127.0.0.1:8000)
python scripts/run_api.py
```

### 2. Frontend Kurulumu
```bash
# Frontend dizinine geçin
cd frontend

# Bağımlılıkları yükleyin
npm install

# Arayüz testlerini çalıştırın (16 test)
npm run test

# Geliştirme sunucusunu başlatın (http://localhost:5173)
npm run dev
```

---

## 🐳 Docker ile Çalıştırma

Proje, hem React arayüzünü hem de FastAPI backend'ini Nginx arkasında tek bir container içinde çalıştıracak şekilde yapılandırılmıştır:

```bash
# İmajı derleyin ve container'ı başlatın
docker build -t custom-search-engine .
docker run -p 8080:10000 custom-search-engine
```
Tarayıcınızdan `http://localhost:8080` adresine giderek arama motorunu kullanabilirsiniz.

---

## 📊 Gelişim Aşamaları Özeti

- **Aşama 1-4:** Tokenizer, Normalizer, Ters Dizin ve Pozisyonel Postings Altyapısı.
- **Aşama 5-7:** Boolean AST Parser (`AND`/`OR`/`NOT`) ve Öbek Arama Motoru.
- **Aşama 8-9:** TF-IDF, Okapi BM25 ve Metadata Alan Ağırlıklandırması.
- **Aşama 10-11:** FastAPI REST API, Swagger Dokümantasyonu ve React 19 Arayüzü.
- **Aşama 12-15:** Çok Katmanlı Docker Mimarisi, IR Değerlendirme Çerçevesi (MRR, MAP, NDCG) ve Min-Max Skor Füzyonu.
- **Aşama 16-17:** 301 Dokümanlık Korpus, Yerel Vektörel Arama (`all-MiniLM-L6-v2`), Sorgu Anlama ve Sonuç Açıklanabilirlik Panelleri.
- **Aşama 18-21:** Uyarlanabilir Sıralama (Adaptive Ranking), Önbellekleme (Caching), Model Ön-Isıtma (Pre-warmup) ve Sıfır Maliyetli Canlı Dağıtım ($0 Render Deployment).

---

## 📜 Lisans

Bu proje eğitim ve kişisel gelişim amaçlı geliştirilmiş olup MIT Lisansı altındadır.
