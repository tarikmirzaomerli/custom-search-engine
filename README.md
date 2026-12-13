# Tarık Search Engine
[![CI](https://github.com/tarikmirzaomerli/custom-search-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/tarikmirzaomerli/custom-search-engine/actions/workflows/ci.yml)

Bilgi Getirimi (Information Retrieval - IR) ve arama motoru mimarilerinin temel prensiplerini incelemek ve uygulamak amacıyla geliştirilmiş bir **arama motoru ve bilgi getirimi projesidir**.

Arama motorunun ters dizin (inverted index) oluşturma, boolean ve öbek sorgusu ayrıştırma, metin normalizasyonu ve sıralama (ranking) mantığı proje içerisinde sıfırdan uygulanmıştır; hazır bir arama motoru kütüphanesine (Elasticsearch, Apache Lucene, Solr vb.) dayanmamaktadır. Yoğun vektör (dense embedding) çıkarımı ve tensör işlemleri için SentenceTransformers, PyTorch (CPU-only), NumPy ve scikit-learn kütüphanelerinden faydalanılmıştır.

🔗 **Canlı Demo:** [https://custom-search-engine-5w7w.onrender.com](https://custom-search-engine-5w7w.onrender.com)  
*(Bu proje mevcut haliyle Render'ın ücretsiz web service katmanında deploy edilmiştir.)*

---

## 📌 Projenin Amacı

1. **Düşük Seviyeli İndeksleme:** Ters Dizin (Inverted Index) ve pozisyonel postings listelerinin veri yapıları düzeyinde nasıl çalıştığını anlamak.
2. **Sözcüksel & Semantik Hibrit Arama:** Klasik probabilistic sıralama (Okapi BM25) ile modern yoğun vektör (Dense Vector Cosine Similarity) yaklaşımlarını birleştirmek.
3. **Ölçülebilir Kalite Değerlendirmesi:** Arama ve sıralama kalitesini standart Information Retrieval metrikleri (P@K, Recall@K, MRR, MAP, NDCG@K) ile ölçmek.
4. **Uçtan Uca Mimari:** FastAPI REST API, React SPA arayüzü, Nginx ters vekil sunucusu ve Docker container mimarisiyle çalışan tam teşekküllü bir sistem kurmak.

---

## 🚀 Temel Özellikler ve Mimari Bileşenler

### 1. Metin İşleme ve İndeksleme (Text Pipeline & Inverted Index)
- **Özel Tokenizer & Normalizer:** Unicode ve Türkçe karakter duyarlı (`I/ı`, `İ/i`), noktalama temizleyen, token pozisyonlarını ve karakter ofsetlerini saklayan regex tabanlı tokenizer.
- **Pozisyonel Ters Dizin (Positional Inverted Index):** Doküman frekansı ($DF$), terim frekansı ($TF$) ve kelime pozisyon dizilerini saklayan bellek-içi (in-memory) postings listesi.

### 2. Sorgu İşleme ve Arama Türleri
- **Boolean AST Ayrıştırıcı:** `AND`, `OR`, `NOT`, örtük (implicit) `AND` ve parantezli ifadeleri ayrıştıran Recursive Descent Parser ve Abstract Syntax Tree (AST) değerlendiricisi.
- **Pozisyonel Öbek Arama (Phrase Search):** Pozisyonel kesişim algoritmasıyla çift tırnaklı tam öbek eşleşmesi (`"binary search"`).
- **Kural Tabanlı Sorgu Anlama (Rule-Based Query Understanding):** Sorgu amacını (tanım, soru, karşılaştırma, kavramsal vb.) sınıflandıran ve zayıf sorgularda kullanıcıya geri bildirim sağlayan analiz katmanı.
- **Otomatik Tamamlama (Suggestions):** İndekslenmiş korpus başlıkları ve terimler üzerinden CPU üzerinde çalışan prefix eşleştirme servisi (`/api/suggestions`).

### 3. Sıralama Stratejileri (Ranking Strategies)
Sistemde farklı sıralama modelleri bağımsız olarak test edilebilir ve karşılaştırılabilir:
- **Baseline:** Basit terim frekansı toplamı ($\sum TF$).
- **TF-IDF:** Logaritmik düzeltmeli terim frekansı - ters doküman frekansı.
- **Okapi BM25:** Doküman uzunluk normalizasyonu ($b$) ve terim doygunluk parametreli ($k_1$) probabilistic sıralama yaklaşımı.
- **BM25 + Boost:** Başlık ve kategori alanlarına ek katsayılar uygulayan metadata destekli sıralama.
- **Semantic Search (Üretim Varsayılanı):** `sentence-transformers/all-MiniLM-L6-v2` modeli kullanılarak CPU üzerinde 384 boyutlu vektörlerle kosinüs benzerliği (Cosine Similarity) hesaplayan semantik arama.
- **Semantic Hybrid:** BM25 ve yoğun vektör skorlarının Min-Max normalizasyonu ve aday birleşimi ($\text{Lexical} \cup \text{Semantic}$) ile harmanlandığı hibrit sıralama.
- **Quality Adaptive Ranker:** Sorgu türüne göre sinyal ağırlıklarını dinamik olarak dengeleyen uyarlanabilir sıralayıcı.

### 4. Sonuç Açıklanabilirliği (Search Result Explainability)
Arayüzde her arama sonucunun altında yer alan *"Bu sonuç neden çıktı?"* panelinde gerçek skor bileşenleri sunulur:
- `semantic_similarity` (Vektörel benzerlik skoru)
- `bm25_score` (Sözcüksel BM25 skoru)
- `tfidf_score` (TF-IDF skoru)
- `title_match` ve `phrase_match` (Başlık ve öbek eşleşme bayrakları)
- `matched_terms` (Sorguyla eşleşen anahtar kelimeler)
- `reason` (Eşleşme gerekçesi özeti)

---

## 📊 Information Retrieval (IR) Değerlendirme Çerçevesi

Sıralama kalitesini ölçmek amacıyla 85 adet etiketli test sorgusu ve $0..3$ ölçekli alaka düzeyi değerlendirmeleri içeren bir benchmark altyapısı kurulmuştur.

Değerlendirilen temel metrikler:
- **Precision@K (P@1, P@5, P@10):** İlk K sonuç içindeki alakalı doküman oranı.
- **Recall@K (Recall@5, Recall@10):** Toplam alakalı dokümanların yakalanma oranı.
- **MRR (Mean Reciprocal Rank):** İlk alakalı sonucun sıralamadaki konumunun harmonik ortalaması.
- **MAP (Mean Average Precision):** Farklı geri çağırma noktalarındaki kesinliklerin ortalaması.
- **NDCG@K (NDCG@5, NDCG@10):** Dereceli alaka düzeylerini ve sıralama derinliğini cezalandıran kazanç metriği.

*Korpus Verisi:* 8 temel bilgisayar bilimleri kategorisine (Algoritmalar, Veri Yapıları, İşletim Sistemleri, Veritabanları, Ağlar, Yazılım Mühendisliği, Programlama Dilleri, Bilgisayar Mimarisi) yayılmış **301 doküman**.

---

## 🛠️ Teknoloji Yığını

| Katman | Teknoloji / Kütüphane | Kullanım Amacı |
|---|---|---|
| **Arama Motoru Çekirdeği** | Python 3.11 | Tokenizer, Ters Dizin, AST Parser, BM25, TF-IDF, Hibrit Skorlama |
| **Yoğun Vektör / ML** | SentenceTransformers, PyTorch (CPU), NumPy, Scikit-learn | 384 boyutlu `all-MiniLM-L6-v2` embedding çıkarımı ve Kosinüs Benzerliği |
| **API Servisi** | FastAPI, Uvicorn, Pydantic | REST API (`/api/search`, `/api/health`, `/api/suggestions`), OpenAPI/Swagger |
| **Kullanıcı Arayüzü** | React 19, TypeScript, Vite | Arama arayüzü, otomatik tamamlama, açıklanabilirlik akordeonları, URL durum senkronizasyonu |
| **Stil ve Tasarım** | Vanilla CSS | Temiz, responsive arama motoru arayüzü |
| **Ters Vekil / Web Sunucu** | Nginx | Statik dosya sunumu ve `/api` ters vekil yönlendirmesi |
| **Konteynerleştirme** | Docker (Multi-stage build) | Node 20 derleme + Python 3.11 / Nginx çalışma ortamı |
| **Test Altyapısı** | Pytest, Vitest | 218 backend birim/entegrasyon testi, 16 frontend testi |

---

## 💻 Yerel Geliştirme ve Çalıştırma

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
.\.venv\Scripts\activate   # Linux/macOS: source .venv/bin/activate

# Paketleri kurun
pip install -e .

# Backend testlerini çalıştırın (218 test)
pytest -v

# API sunucusunu başlatın (http://127.0.0.1:8000)
python scripts/run_api.py
```

### 2. Frontend Kurulumu
```bash
# Frontend klasörüne geçin
cd frontend

# Bağımlılıkları yükleyin
npm install

# Frontend testlerini çalıştırın (16 test)
npm run test

# Geliştirme sunucusunu başlatın (http://localhost:5173)
npm run dev
```

---

## 🐳 Docker ile Çalıştırma

Proje, React derleme çıktısını ve FastAPI backend'ini Nginx arkasında tek bir container içinde çalıştıracak çok aşamalı (multi-stage) bir `Dockerfile` içerir:

- **Stage 1 (Frontend Builder):** `node:20-alpine` imajı ile `npm run build` çalıştırılır.
- **Stage 2 (Runtime):** `python:3.11-slim` imajı üzerine Nginx, PyTorch (CPU-only) ve backend bağımlılıkları kurulur. Model ağırlıkları derleme sırasında imaja gömülür.

```bash
# Docker imajını derleyin
docker build -t custom-search-engine .

# Container'ı başlatın (Host 8080 portunu Container 10000 portuna yönlendirir)
docker run -p 8080:10000 custom-search-engine
```

Tarayıcınızdan `http://localhost:8080` adresine giderek arama motorunu kullanabilirsiniz.

---

## 📈 Proje Gelişim Aşamaları Özeti

- **Faz 1-4:** Tokenizer, Normalizer, Ters Dizin (Inverted Index) ve Pozisyonel Postings Altyapısı.
- **Faz 5-7:** Boolean AST Ayrıştırıcı (`AND`/`OR`/`NOT`) ve Pozisyonel Öbek Arama Motoru.
- **Faz 8-9:** TF-IDF, Okapi BM25 ve Metadata Alan Ağırlıklandırması (Title/Category Boosting).
- **Faz 10-11:** FastAPI REST API, Swagger Dokümantasyonu ve React 19 Arayüzü.
- **Faz 12-15:** Çok Katmanlı Docker Mimarisi, IR Değerlendirme Çerçevesi (MRR, MAP, NDCG) ve Min-Max Skor Füzyonu.
- **Faz 16-17:** 301 Dokümanlık Korpus, Yerel Vektörel Arama (`all-MiniLM-L6-v2`), Kural Tabanlı Sorgu Anlama ve Sonuç Açıklanabilirlik Panelleri.
- **Faz 18-21:** Uyarlanabilir Sıralama (Adaptive Ranking), Önbellekleme (Caching), Model Ön-Isıtma (Pre-warmup) ve Render Web Service Canlı Dağıtımı.
