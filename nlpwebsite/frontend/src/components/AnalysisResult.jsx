import React from 'react';

const AnalysisResult = ({ data }) => {
    const { text, clauses } = data;

    // Simple Highlighting logic
    // We need to render the text and highlight spans based on clause matches.
    // Since 'clauses' has 'text' (snippet), we will replace occurrences in the full text.
    // Note: This is a simple visualizer, it might not handle overlapping perfect. Each chunk has an ID.

    // Actually, 'analyze_document' returns chunks associated with lines/paragraphs.
    // So we can just map over chunks if we assume 'analyze_document' returns ALL chunks including non-matches?
    // Our mock engine only returned matches.
    // To make it look good, let's just display the list of clauses found.
    // OR, we can try to display the full text with highlights.

    return (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 h-[calc(100vh-200px)]">
            {/* Main Text Content */}
            <div className="lg:col-span-2 glass-panel p-6 overflow-y-auto custom-scrollbar">
                <h3 className="text-xl font-bold mb-4 sticky top-0 bg-dark/95 p-2 rounded-lg">Document Preview</h3>
                <div className="space-y-4 font-mono text-sm leading-relaxed text-slate-300 whitespace-pre-wrap">
                    {text}
                </div>
            </div>

            {/* Analysis Sidebar */}
            <div className="glass-panel p-6 overflow-y-auto">
                <h3 className="text-xl font-bold mb-6 flex items-center">
                    Analysis Report
                    <span className="ml-2 text-xs bg-slate-700 px-2 py-1 rounded-full">{clauses.length} Issues</span>
                </h3>

                <div className="space-y-4">
                    {clauses.map((clause, idx) => (
                        <div key={idx} className="p-4 rounded-lg bg-slate-800/50 border border-slate-700 hover:border-primary transition-colors cursor-pointer group">
                            <div className="flex justify-between items-start mb-2">
                                <span className="text-xs font-bold uppercase tracking-wider text-slate-400">{clause.type}</span>
                                <span className={`text-xs px-2 py-0.5 rounded-full font-bold ${clause.risk_score === 'High' ? 'bg-red-500/20 text-red-500' :
                                    clause.risk_score === 'Medium' ? 'bg-yellow-500/20 text-yellow-500' :
                                        'bg-green-500/20 text-green-500'
                                    }`}>
                                    {clause.risk_score} Risk
                                </span>
                            </div>
                            <p className="text-sm text-slate-200 italic border-l-2 border-slate-600 pl-3 group-hover:border-primary">
                                "{clause.text}"
                            </p>
                            {clause.detected_keywords && clause.detected_keywords.length > 0 && (
                                <div className="mt-3 flex flex-wrap gap-2">
                                    {clause.detected_keywords.map((k, i) => (
                                        <span key={i} className="text-[10px] bg-slate-900 px-1.5 py-0.5 rounded text-slate-500">#{k}</span>
                                    ))}
                                </div>
                            )}
                        </div>
                    ))}

                    {clauses.length === 0 && (
                        <div className="text-center text-slate-500 py-12">
                            No significant clauses detected.
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};

export default AnalysisResult;
