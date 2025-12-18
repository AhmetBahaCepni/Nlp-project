import React, { useRef, useState } from 'react';

const UploadSection = ({ onUpload, loading, label = "Upload Document", multiple = false }) => {
    const [dragActive, setDragActive] = useState(false);
    const [fileName, setFileName] = useState(null);
    const inputRef = useRef(null);

    const handleDrag = (e) => {
        e.preventDefault();
        e.stopPropagation();
        if (e.type === "dragenter" || e.type === "dragover") {
            setDragActive(true);
        } else if (e.type === "dragleave") {
            setDragActive(false);
        }
    };

    const sameDrop = (e) => {
        e.preventDefault();
        e.stopPropagation();
        setDragActive(false);
        if (e.dataTransfer.files && e.dataTransfer.files[0]) {
            setFileName(e.dataTransfer.files[0].name);
            onUpload(e.dataTransfer.files);
        }
    };

    const handleChange = (e) => {
        e.preventDefault();
        if (e.target.files && e.target.files[0]) {
            setFileName(e.target.files[0].name);
            onUpload(e.target.files);
        }
    };

    return (
        <div
            className={`relative p-8 border-2 border-dashed rounded-xl transition-all duration-300 ${dragActive ? 'border-primary bg-primary/10' : 'border-slate-600 hover:border-slate-500'}`}
            onDragEnter={handleDrag}
            onDragLeave={handleDrag}
            onDragOver={handleDrag}
            onDrop={sameDrop}
        >
            <input
                ref={inputRef}
                type="file"
                className="hidden"
                onChange={handleChange}
                accept=".txt,.pdf"
            />

            <div className="flex flex-col items-center justify-center space-y-4">
                <div className={`p-4 rounded-full bg-slate-800 ${loading ? 'animate-pulse' : ''}`}>
                    <svg className="w-8 h-8 text-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                    </svg>
                </div>
                <div>
                    <p className="text-lg font-medium text-slate-200">{label}</p>
                    {fileName ? (
                        <p className="text-sm text-green-400 mt-1 font-semibold">Selected: {fileName}</p>
                    ) : (
                        <p className="text-sm text-slate-500 mt-1">Drag & drop or click to upload PDF/TXT</p>
                    )}
                </div>
                <button
                    onClick={() => inputRef.current.click()}
                    disabled={loading}
                    className="btn-primary"
                >
                    {loading ? 'Processing...' : 'Select File'}
                </button>
            </div>
        </div>
    );
};

export default UploadSection;
