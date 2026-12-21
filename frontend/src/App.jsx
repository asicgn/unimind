
import { useState } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000/api/analyze";

// Each example contains content for EVERY result section: summary, key points,
// action items (owner + priority), decisions and missing info.
const examples = [
  {
    label: "Project Meeting",
    text: `UniMind Project Meeting Notes
Today we discussed what needs to be done before the next demo. The team decided to fix the existing bugs first, before adding new features. We also agreed to return plain JSON instead of using a database for now.
Tasks:
- Efe will finish the backend API tests by Friday. This is urgent, high priority.
- Asiye will update the home page design by next week, medium priority.
- Esra will test the AI analysis results with different sample texts, low priority.
- The presentation file needs editing, but nobody discussed who will do it.
The demo date is not confirmed yet. It is also unclear who will design the logo.`
  },
  {
    label: "Lecture Note",
    text: `Database Systems Lecture Notes
In today's class we covered normalization. It was stressed that 1NF, 2NF and 3NF are essential to avoid data redundancy. The instructor said relational databases are better than NoSQL for consistency.
Assignments and tasks:
- Ahmet will prepare the sample SQL queries by Friday, this is urgent.
- As a group, we will draw an ER diagram in next week's lab.
- Zeynep will share a normalization summary by Thursday, medium priority.
The project group decided to use a relational database instead of NoSQL. It was also agreed that the report will be written in English.
The submission time for the ER diagram is not clear yet. The lab classroom was not announced either.`
  },
  {
    label: "Research Plan",
    text: `AI Research Assignment Plan
In class we talked about the use of artificial intelligence in education. AI can help students learn at their own pace, but there are concerns about data privacy and incorrect results. Machine learning was described as an important part of AI.
To do:
- Isa will find two academic articles for the assignment, the deadline is next Wednesday, high priority.
- Suleyman will prepare a short summary on data privacy, medium priority.
- Zafer will format the references in APA style, low priority.
The team decided to focus the assignment on education. It was agreed that the presentation will not exceed 10 minutes.
The required page count was not specified. The presentation day is not confirmed yet.`
  }
];

function App() {
  const [text, setText] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [copyMessage, setCopyMessage] = useState("");

  const analyzeText = async () => {
    if (text.trim().length < 20) {
      setError("Please enter at least 20 characters to analyze.");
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
          `Server error: ${response.status}`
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
          ? "Could not connect to the backend server. Make sure the backend is running."
          : err.message
      );
    } finally {
      setLoading(false);
    }
  };

  const copyResult = async () => {
    if (!result) return;

    const output = `
UniMind - AI Text Analysis

Word Count: ${result.wordCount}
Sentence Count: ${result.sentenceCount}
Unique Words: ${result.uniqueCount}
Average Words/Sentence: ${result.average}

SUMMARY:
${result.summary}

KEY POINTS:
${result.keyPoints.join("\n")}

ACTION ITEMS:
${result.actionItems.map(item =>
  `Task: ${item.task}\nOwner: ${item.owner}\nPriority: ${item.priority}`
).join("\n\n")}

DECISIONS:
${result.decisions.join("\n")}

MISSING INFO:
${result.missingInfo.join("\n")}
`;

    try {
      await navigator.clipboard.writeText(output);
      setCopyMessage("Results copied!");
    } catch {
      setCopyMessage("Copy failed.");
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
            Discover knowledge,
            <br />
            <span>make learning easier.</span>
          </h1>

          <p>
            Analyze your notes, find the key points and
            turn messy text into clear, organized knowledge.
          </p>
        </section>

        <section className="workspace">
          <div className="section-heading">
            <div>
              <h2>Text Analysis</h2>
              <p>Enter the text you want to analyze below.</p>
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
              placeholder="Type or paste your text here..."
            />

            <div className="input-footer">
              <span>{text.length} characters</span>
              <span>
                {text.trim()
                  ? text.trim().split(/\s+/).length
                  : 0} words
              </span>
            </div>
          </div>

          <div className="examples">
            <span>SAMPLE TEXTS:</span>

            {examples.map((example, index) => (
              <button
                key={index}
                title={example.label}
                onClick={() => {
                  setText(example.text);
                  setResult(null);
                  setError("");
                }}
              >
                {example.label}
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
              <>Analyzing...</>
            ) : (
              <>✦ Analyze Text <span>→</span></>
            )}
          </button>

          {loading && (
            <div className="loading-area">
              <div className="loader"></div>
              <p>AI is analyzing your text...</p>
            </div>
          )}

          {result && (
            <section className="results">
              <div className="result-heading">
                <div>
                  <span className="result-tag">
                    ANALYSIS COMPLETE
                  </span>
                  <h2>Analysis Results</h2>
                </div>

                <button
                  className="copy-button"
                  onClick={copyResult}
                >
                  <span>▣</span> Copy Results
                </button>
              </div>

              {copyMessage && <p>{copyMessage}</p>}

              <div className="stats-grid">
                <div className="stat-card">
                  <span>Word Count</span>
                  <strong>{result.wordCount}</strong>
                </div>

                <div className="stat-card">
                  <span>Sentence Count</span>
                  <strong>{result.sentenceCount}</strong>
                </div>

                <div className="stat-card">
                  <span>Unique Words</span>
                  <strong>{result.uniqueCount}</strong>
                </div>

                <div className="stat-card">
                  <span>Words / Sentence</span>
                  <strong>{result.average}</strong>
                </div>
              </div>

              <div className="result-card">
                <h3>✦ Summary</h3>
                <p>{result.summary}</p>
              </div>

              <div className="result-card">
                <h3>⌕ Key Points</h3>
                {result.keyPoints.length > 0 ? (
                  <ul>
                    {result.keyPoints.map((item, index) => (
                      <li key={index}>{item}</li>
                    ))}
                  </ul>
                ) : (
                  <p>No key points found.</p>
                )}
              </div>

              <div className="result-card">
                <h3>✓ Action Items</h3>

                {result.actionItems.length > 0 ? (
                  <ul>
                    {result.actionItems.map((item, index) => (
                      <li key={index}>
                        <strong>{item.task}</strong>
                        <p>Owner: {item.owner}</p>
                        <p>Priority: {item.priority}</p>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p>No action items found.</p>
                )}
              </div>

              <div className="result-card">
                <h3>◆ Decisions</h3>

                {result.decisions.length > 0 ? (
                  <ul>
                    {result.decisions.map((item, index) => (
                      <li key={index}>{item}</li>
                    ))}
                  </ul>
                ) : (
                  <p>No decisions found.</p>
                )}
              </div>

              <div className="result-card">
                <h3>! Missing Info</h3>

                {result.missingInfo.length > 0 ? (
                  <ul>
                    {result.missingInfo.map((item, index) => (
                      <li key={index}>{item}</li>
                    ))}
                  </ul>
                ) : (
                  <p>No missing information found.</p>
                )}
              </div>

              <p className="disclaimer">
                This analysis was generated by the AI-powered
                backend service.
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
