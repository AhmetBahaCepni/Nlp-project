import React, { useState } from 'react';
import UploadSection from './components/UploadSection';
import AnalysisResult from './components/AnalysisResult';
import ComparisonView from './components/ComparisonView';

function App() {
  const [view, setView] = useState('analysis'); // 'analysis' or 'compare'
  const [analysisResult, setAnalysisResult] = useState(null);
  const [comparisonResult, setComparisonResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleAnalysisUpload = async (file) => {
    setLoading(true);
    try {
      // Send file directly to /api/analyze
      const formData = new FormData();
      formData.append('file', file);

      const analyzeRes = await fetch('http://localhost:5000/api/analyze', {
        method: 'POST',
        body: formData, // fetch sets content-type multipart/form-data automatically
      });

      const result = await analyzeRes.json();
      if (result.error) throw new Error(result.error);

      // result is [{type:..., text:..., ...}]
      setAnalysisResult({ fileName: file.name, clauses: result });
    } catch (err) {
      alert('Error: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleComparisonUpload = async (file1, file2) => {
    setLoading(true);
    try {
      const formData = new FormData();
      formData.append('file1', file1);
      formData.append('file2', file2);

      const res = await fetch('http://localhost:5000/api/compare', {
        method: 'POST',
        body: formData,
      });

      const result = await res.json();
      if (result.error) throw new Error(result.error);

      setComparisonResult({
        doc1: { name: file1.name },
        doc2: { name: file2.name },
        comparison: result // { summary:..., details:... }
      });
    } catch (err) {
      alert(err.message);
    } finally {
      setLoading(false);
    }
  }

  const uploadFile = async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    const res = await fetch('http://localhost:5000/api/upload', { method: 'POST', body: formData });
    return res.json();
  }

  return (
    <div className="min-h-screen bg-dark text-white p-8">
      <header className="mb-12 flex justify-between items-center">
        <div>
          <h1 className="text-4xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-primary to-secondary">
            ContractAI
          </h1>
          <p className="text-slate-400 mt-2">Intelligent Contract Analysis & Comparison</p>
        </div>
        <div className="flex space-x-4 bg-panel/50 p-1 rounded-lg backdrop-blur-sm">
          <button
            onClick={() => setView('analysis')}
            className={`px-4 py-2 rounded-md transition-all ${view === 'analysis' ? 'bg-primary text-white shadow-lg' : 'text-slate-400 hover:text-white'}`}
          >
            Analysis
          </button>
          <button
            onClick={() => setView('compare')}
            className={`px-4 py-2 rounded-md transition-all ${view === 'compare' ? 'bg-secondary text-white shadow-lg' : 'text-slate-400 hover:text-white'}`}
          >
            Comparison
          </button>
        </div>
      </header>

      <main className="max-w-7xl mx-auto transition-all duration-500 ease-in-out">
        {view === 'analysis' ? (
          <div className="space-y-8 animate-fade-in">
            {!analysisResult && (
              <div className="glass-panel p-12 text-center">
                <h2 className="text-2xl font-semibold mb-6">Analyze a Contract</h2>
                <UploadSection onUpload={(files) => handleAnalysisUpload(files[0])} loading={loading} />
              </div>
            )}

            {analysisResult && (
              <div className="animate-slide-up">
                <button onClick={() => setAnalysisResult(null)} className="mb-4 text-sm text-primary hover:underline">
                  ← Upload New Document
                </button>
                <AnalysisResult data={analysisResult} />
              </div>
            )}
          </div>
        ) : (
          <div className="space-y-8 animate-fade-in">
            {!comparisonResult && (
              <div className="glass-panel p-12 text-center">
                <h2 className="text-2xl font-semibold mb-6">Compare Two Contracts</h2>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                  <UploadSection
                    label="Document A (Original)"
                    onUpload={(files) => {
                      // State for file 1
                      window.file1 = files[0];
                      if (window.file2) handleComparisonUpload(window.file1, window.file2);
                    }}
                    loading={loading}
                    multiple={false}
                  />
                  <UploadSection
                    label="Document B (Modified)"
                    onUpload={(files) => {
                      window.file2 = files[0];
                      if (window.file1) handleComparisonUpload(window.file1, window.file2);
                    }}
                    loading={loading}
                    multiple={false}
                  />
                </div>
                <p className="mt-4 text-slate-500 text-sm">Upload both files to start comparison</p>
              </div>
            )}

            {comparisonResult && (
              <div className="animate-slide-up">
                <button onClick={() => { setComparisonResult(null); window.file1 = null; window.file2 = null; }} className="mb-4 text-sm text-secondary hover:underline">
                  ← Start New Comparison
                </button>
                <ComparisonView data={comparisonResult} />
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
