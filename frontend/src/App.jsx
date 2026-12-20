
import { useState } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000/api/analyze";

const examples = [
  "Yapay zeka, bilgisayarların insan zekasını taklit ederek öğrenmesini, problem çözmesini ve karar vermesini sağlayan teknolojidir.",
  "Veri madenciliği, büyük veri kümeleri içerisinden anlamlı bilgiler ve gizli örüntüler keşfetme sürecidir.",
  "Makine öğrenmesi, bilgisayarların açıkça programlanmadan verilerden öğrenmesini sağlayan yapay zeka alanıdır."
];

function App() {
  const [text, setText] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [copyMessage, setCopyMessage] = useState("");

  const analyzeText = async () => {
    if (text.trim().length < 20) {
      setError("Lütfen analiz için en az 20 karakter girin.");
      return;
    }

    setError("");
    setCopyMessage("");
    setLoading(true);
    setResult(null);

    try {
      const response = await fetch(API_URL, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          text: text.trim()
        })
      });

      const data = await response.json().catch(() => ({}));

      if (!response.ok) {
        throw new Error(
          data.error || data.detail || data.message ||
          `Sunucu hatası: ${response.status}`
        );
      }

      const words = text.trim().split(/\s+/);
      const sentences = text.split(/[.!?]+/).filter(s => s.trim());

      const uniqueWords = new Set(
        words.map(word =>
          word.toLowerCase().replace(/[.,!?;:]/g, "")
        )
      );

      const average = sentences.length
        ? (words.length / sentences.length).toFixed(1)
        : words.length;

      setResult({
        wordCount: words.length,
        sentenceCount: sentences.length,
        uniqueCount: uniqueWords.size,
        average,
        summary: data.summary,
        keyPoints: data.key_points ?? [],
        actionItems: (data.action_items ?? []).map(item =>
          typeof item === "string"
            ? { task: item, owner: "Not specified", priority: "Not specified" }
            : item
        ),
        decisions: data.decisions ?? [],
        missingInfo: data.missing_info ?? []
      });

    } catch (err) {
      console.error("Analysis error:", err);

      setError(
        err.message === "Failed to fetch"
          ? "Backend sunucusuna bağlanılamadı. Backend'in çalıştığından emin olun."
          : err.message
      );
    } finally {
      setLoading(false);
    }
  };

  const copyResult = async () => {
    if (!result) return;

    const output = `
UniMind - AI Metin Analizi

Kelime Sayısı: ${result.wordCount}
Cümle Sayısı: ${result.sentenceCount}
Benzersiz Kelime: ${result.uniqueCount}
Ortalama Kelime/Cümle: ${result.average}

ÖZET:
${result.summary}

ANA FİKİRLER:
${result.keyPoints.join("\n")}

GÖREV LİSTESİ:
${result.actionItems.map(item =>
  `Görev: ${item.task}\nSorumlu: ${item.owner}\nÖncelik: ${item.priority}`
).join("\n\n")}

ALINAN KARARLAR:
${result.decisions.join("\n")}

EKSİK BİLGİLER:
${result.missingInfo.join("\n")}
`;

    try {
      await navigator.clipboard.writeText(output);
      setCopyMessage("Sonuçlar kopyalandı!");
    } catch {
      setCopyMessage("Kopyalama başarısız oldu.");
    }
  };

  return (
    <div className="app">
      <header className="navbar">
        <div className="brand">
          <div className="brand-icon">U</div>
          <span>UniMind</span>
        </div>
        <div className="nav-label">AI POWERED LEARNING</div>
      </header>

      <main className="main-container">
        <section className="hero">
          <div className="hero-tag">
            <span className="status-dot"></span>
            INTELLIGENT TEXT ANALYSIS
          </div>

          <h1>
            Bilgiyi keşfet,
            <br />
            <span>öğrenmeyi kolaylaştır.</span>
          </h1>

          <p>
            Metinlerini analiz et, önemli noktaları keşfet ve
            bilgiyi daha anlaşılır hale getir.
          </p>
        </section>

        <section className="workspace">
          <div className="section-heading">
            <div>
              <h2>Metin Analizi</h2>
              <p>Analiz etmek istediğin metni aşağıya gir.</p>
            </div>
            <span className="ai-badge">✦ AI ASSISTED</span>
          </div>

          <div className="input-card">
            <textarea
              value={text}
              onChange={(e) => {
                setText(e.target.value);
                setError("");
              }}
              placeholder="Metnini buraya yaz veya yapıştır..."
            />

            <div className="input-footer">
              <span>{text.length} karakter</span>
              <span>
                {text.trim()
                  ? text.trim().split(/\s+/).length
                  : 0} kelime
              </span>
            </div>
          </div>

          <div className="examples">
            <span>ÖRNEK METİNLER:</span>

            {examples.map((example, index) => (
              <button
                key={index}
                onClick={() => {
                  setText(example);
                  setResult(null);
                  setError("");
                }}
              >
                Örnek {index + 1}
              </button>
            ))}
          </div>

          {error && (
            <div className="error-message">
              {error}
            </div>
          )}

          <button
            className="analyze-button"
            onClick={analyzeText}
            disabled={loading}
          >
            {loading ? (
              <>Analiz ediliyor...</>
            ) : (
              <>✦ Metni Analiz Et <span>→</span></>
            )}
          </button>

          {loading && (
            <div className="loading-area">
              <div className="loader"></div>
              <p>Yapay zeka metnini analiz ediyor...</p>
            </div>
          )}

          {result && (
            <section className="results">
              <div className="result-heading">
                <div>
                  <span className="result-tag">
                    ANALİZ TAMAMLANDI
                  </span>
                  <h2>Analiz Sonuçları</h2>
                </div>

                <button
                  className="copy-button"
                  onClick={copyResult}
                >
                  <span>▣</span> Sonuçları Kopyala
                </button>
              </div>

              {copyMessage && <p>{copyMessage}</p>}

              <div className="stats-grid">
                <div className="stat-card">
                  <span>Kelime Sayısı</span>
                  <strong>{result.wordCount}</strong>
                </div>

                <div className="stat-card">
                  <span>Cümle Sayısı</span>
                  <strong>{result.sentenceCount}</strong>
                </div>

                <div className="stat-card">
                  <span>Benzersiz Kelime</span>
                  <strong>{result.uniqueCount}</strong>
                </div>

                <div className="stat-card">
                  <span>Kelime / Cümle</span>
                  <strong>{result.average}</strong>
                </div>
              </div>

              <div className="result-card">
                <h3>✦ Metin Özeti</h3>
                <p>{result.summary}</p>
              </div>

              <div className="result-card">
                <h3>⌕ Ana Fikirler</h3>
                {result.keyPoints.length > 0 ? (
                  <ul>
                    {result.keyPoints.map((item, index) => (
                      <li key={index}>{item}</li>
                    ))}
                  </ul>
                ) : (
                  <p>Bu bölüm için bilgi bulunamadı.</p>
                )}
              </div>

              <div className="result-card">
                <h3>✓ Görev Listesi</h3>

                {result.actionItems.length > 0 ? (
                  <ul>
                    {result.actionItems.map((item, index) => (
                      <li key={index}>
                        <strong>{item.task}</strong>
                        <p>Sorumlu: {item.owner}</p>
                        <p>Öncelik: {item.priority}</p>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p>Belirtilmiş bir görev bulunamadı.</p>
                )}
              </div>

              <div className="result-card">
                <h3>◆ Alınan Kararlar</h3>

                {result.decisions.length > 0 ? (
                  <ul>
                    {result.decisions.map((item, index) => (
                      <li key={index}>{item}</li>
                    ))}
                  </ul>
                ) : (
                  <p>Belirtilmiş bir karar bulunamadı.</p>
                )}
              </div>

              <div className="result-card">
                <h3>! Eksik Bilgiler</h3>

                {result.missingInfo.length > 0 ? (
                  <ul>
                    {result.missingInfo.map((item, index) => (
                      <li key={index}>{item}</li>
                    ))}
                  </ul>
                ) : (
                  <p>Eksik bilgi bulunamadı.</p>
                )}
              </div>

              <p className="disclaimer">
                Bu analiz yapay zeka destekli backend servisi
                üzerinden oluşturulmuştur.
              </p>
            </section>
          )}
        </section>
      </main>

      <footer>
        <span>UniMind © 2026</span>
        <span>Learn Smarter. Think Better.</span>
      </footer>
    </div>
  );
}

export default App;
