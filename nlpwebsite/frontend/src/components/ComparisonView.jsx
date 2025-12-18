import React from 'react';
import { CheckCircle2, AlertTriangle, Scale } from 'lucide-react'; // Assuming you have lucide-react or similar

const ComparisonView = ({ data }) => {
    const { doc1, doc2, comparison } = data;
    const { summary, details } = comparison;

    const clauseLabels = Object.keys(details);

    return (
        <div className="space-y-8 animate-fade-in">
            {/* Header / Summary */}
            <div className="glass-panel p-8">
                <div className="flex items-center space-x-4 mb-6">
                    <div className="p-3 bg-primary/20 rounded-full">
                        <Scale className="text-primary w-8 h-8" />
                    </div>
                    <div>
                        <h3 className="text-2xl font-bold text-white">Comparison Report</h3>
                        <p className="text-slate-400">Comparing <span className="text-primary">{doc1.name}</span> vs <span className="text-secondary">{doc2.name}</span></p>
                    </div>
                </div>

                <div className="grid grid-cols-2 lg:grid-cols-4 gap-6">
                    <StatCard label="Common Clauses" value={summary.common_labels.length} color="purple" icon={<CheckCircle2 />} />
                    <StatCard label="Total Clauses (A)" value={summary.total_clauses_a} color="blue" />
                    <StatCard label="Total Clauses (B)" value={summary.total_clauses_b} color="pink" />
                    <StatCard label="Differences" value={summary.unique_labels_a.length + summary.unique_labels_b.length} color="amber" icon={<AlertTriangle />} />
                </div>
            </div>

            {/* Side by Side Clause View */}
            <div className="space-y-6">
                <h4 className="text-xl font-semibold px-2">Clause-by-Clause Analysis</h4>

                {/* Only display Common Labels here */}
                {summary.common_labels.map((label, idx) => {
                    const clauseData = details[label];
                    const textA = clauseData.doc_a && clauseData.doc_a.length > 0 ? clauseData.doc_a[0] : "Not found";
                    const textB = clauseData.doc_b && clauseData.doc_b.length > 0 ? clauseData.doc_b[0] : "Not found";

                    const isDifferent = textA !== textB; // Simple string check, could be smarter diff

                    return (
                        <div key={idx} className="glass-panel overflow-hidden border border-slate-700/50 hover:border-slate-600 transition-colors">
                            <div className="bg-slate-800/80 px-6 py-3 border-b border-slate-700 block">
                                <span className="font-bold text-slate-200">{label}</span>
                                {isDifferent && <span className="ml-3 text-xs bg-amber-500/20 text-amber-300 px-2 py-1 rounded-full">Modified</span>}
                            </div>

                            <div className="grid grid-cols-1 md:grid-cols-2 divide-y md:divide-y-0 md:divide-x divide-slate-700">
                                {/* Doc A Side */}
                                <div className="p-6 bg-slate-900/30">
                                    <div className="text-xs text-slate-500 mb-2 uppercase tracking-wider font-semibold">Original (Doc A)</div>
                                    <p className="text-sm text-slate-300 whitespace-pre-wrap leading-relaxed">
                                        {textA}
                                    </p>
                                </div>

                                {/* Doc B Side */}
                                <div className={`p-6 ${isDifferent ? 'bg-amber-900/10' : 'bg-slate-900/30'}`}>
                                    <div className="text-xs text-slate-500 mb-2 uppercase tracking-wider font-semibold">Modified (Doc B)</div>
                                    <p className="text-sm text-slate-300 whitespace-pre-wrap leading-relaxed">
                                        {textB}
                                    </p>
                                </div>
                            </div>
                        </div>
                    )
                })}
            </div>

            {/* Unique to Doc A */}
            {summary.unique_labels_a && summary.unique_labels_a.length > 0 && (
                <div className="space-y-6">
                    <h4 className="text-xl font-semibold px-2 text-primary">Unique to {doc1.name}</h4>
                    {summary.unique_labels_a.map((label, idx) => {
                        const text = details[label]?.doc_a?.[0] || "Content not available";
                        return (
                            <div key={idx} className="glass-panel p-6 border-l-4 border-l-primary bg-slate-900/30">
                                <h5 className="font-bold text-slate-200 mb-2">{label}</h5>
                                <p className="text-sm text-slate-300 whitespace-pre-wrap leading-relaxed">{text}</p>
                            </div>
                        )
                    })}
                </div>
            )}

            {/* Unique to Doc B */}
            {summary.unique_labels_b && summary.unique_labels_b.length > 0 && (
                <div className="space-y-6">
                    <h4 className="text-xl font-semibold px-2 text-secondary">Unique to {doc2.name}</h4>
                    {summary.unique_labels_b.map((label, idx) => {
                        const text = details[label]?.doc_b?.[0] || "Content not available";
                        return (
                            <div key={idx} className="glass-panel p-6 border-l-4 border-l-secondary bg-slate-900/30">
                                <h5 className="font-bold text-slate-200 mb-2">{label}</h5>
                                <p className="text-sm text-slate-300 whitespace-pre-wrap leading-relaxed">{text}</p>
                            </div>
                        )
                    })}
                </div>
            )}
        </div>
    );
};

// Helper for stats
const StatCard = ({ label, value, color, icon }) => (
    <div className={`p-4 rounded-xl bg-slate-800/50 border border-slate-700/50 flex items-center space-x-4`}>
        {icon && <div className={`text-${color}-500`}>{icon}</div>}
        <div>
            <div className="text-2xl font-bold text-slate-100">{value}</div>
            <div className="text-xs text-slate-400 uppercase tracking-wide">{label}</div>
        </div>
    </div>
);

export default ComparisonView;
