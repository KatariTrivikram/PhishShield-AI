import { useState } from 'react';
import { Search, ShieldAlert, ShieldCheck, AlertTriangle } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

interface LookupResponse {
  url: string;
  ml_verdict: string;
  threat_intel_verdict: string;
  combined_risk_score: number;
  top_factors: { feature: string; value: number }[];
  cached: boolean;
  response_time_ms: number;
  model_version: string;
}

// Helper for Tailwind classes
function cn(...inputs: (string | undefined | null | false)[]) {
  return twMerge(clsx(inputs));
}

// Circular Risk Meter Component
function RiskMeter({ score }: { score: number }) {
  const radius = 60;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - score * circumference;

  let color = 'text-[#22C55E]'; // Success
  if (score > 0.85) color = 'text-[#EF4444]'; // Danger
  else if (score > 0.3) color = 'text-[#F59E0B]'; // Warning

  return (
    <div className="relative flex items-center justify-center">
      {/* Background circle */}
      <svg className="w-40 h-40 transform -rotate-90">
        <circle
          cx="80"
          cy="80"
          r={radius}
          stroke="currentColor"
          strokeWidth="12"
          fill="transparent"
          className="text-white/10"
        />
        {/* Animated progress circle */}
        <motion.circle
          initial={{ strokeDashoffset: circumference }}
          animate={{ strokeDashoffset }}
          transition={{ duration: 1, ease: "easeOut" }}
          cx="80"
          cy="80"
          r={radius}
          stroke="currentColor"
          strokeWidth="12"
          fill="transparent"
          strokeLinecap="round"
          strokeDasharray={circumference}
          className={color}
        />
      </svg>
      {/* Score text in center */}
      <div className="absolute flex flex-col items-center justify-center">
        <motion.span 
          initial={{ opacity: 0, scale: 0.5 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.5 }}
          className={cn("text-4xl font-bold tracking-tighter", color)}
        >
          {Math.round(score * 100)}<span className="text-xl">%</span>
        </motion.span>
        <span className="text-xs font-medium text-slate-400 uppercase tracking-widest mt-1">Risk</span>
      </div>
    </div>
  );
}

export default function LookupPage() {
  const [value, setValue] = useState('');
  const [type, setType] = useState('url');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<LookupResponse | null>(null);
  const [error, setError] = useState('');

  const handleLookup = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!value) return;
    setLoading(true);
    setError('');
    setResult(null);

    try {
      const res = await fetch('http://localhost:8000/api/v1/lookup', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ indicator_type: type, value }),
      });
      if (!res.ok) throw new Error('Lookup failed');
      const data = await res.json();
      setResult(data);
    } catch (err: any) {
      setError(err.message || 'Something went wrong. Make sure the backend is running.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col items-center max-w-4xl mx-auto w-full space-y-12 py-10">
      
      {/* Header */}
      <div className="text-center space-y-4">
        <h1 className="text-4xl md:text-5xl font-extrabold tracking-tight text-slate-900 dark:text-white">
          Threat Intelligence <span className="text-blue-600 dark:text-blue-500">Lookup</span>
        </h1>
        <p className="text-lg text-slate-600 dark:text-slate-400 max-w-xl mx-auto">
          Scan URLs, emails, or crypto wallets against the PhishShield detection engine and signature database.
        </p>
      </div>

      {/* Search Form */}
      <div className="w-full relative group">
        {/* Removed AI Glow */}
        <form onSubmit={handleLookup} className="relative bg-white dark:bg-slate-900 p-2 md:p-3 rounded-2xl border border-slate-200 dark:border-slate-800 shadow-sm dark:shadow-2xl z-10">
          <div className="flex flex-col md:flex-row gap-2">
            <select
              value={type}
              onChange={(e) => setType(e.target.value)}
              className="px-4 py-4 md:py-3 bg-slate-50 hover:bg-slate-100 dark:bg-slate-950 dark:hover:bg-slate-800 border border-slate-200 dark:border-slate-800 rounded-xl focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500 font-medium text-slate-900 dark:text-slate-200 min-w-[120px] transition-all cursor-pointer"
            >
              <option value="url">URL</option>
              <option value="email">Email</option>
              <option value="wallet">Wallet</option>
            </select>
            
            <input
              type="text"
              value={value}
              onChange={(e) => setValue(e.target.value)}
              placeholder={`Enter ${type} to scan...`}
              className="flex-1 px-5 py-4 md:py-3 bg-slate-50 hover:bg-slate-100 dark:bg-slate-950 dark:hover:bg-slate-800 border border-slate-200 dark:border-slate-800 rounded-xl focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500 text-slate-900 dark:text-white placeholder-slate-400 dark:placeholder-slate-500 transition-all font-mono"
            />
            
            <button
              type="submit"
              disabled={loading}
              className="px-8 py-4 md:py-3 bg-blue-600 text-white font-semibold rounded-xl hover:bg-blue-700 focus:ring-4 focus:ring-blue-500/30 disabled:opacity-50 disabled:cursor-not-allowed transition-all flex items-center justify-center space-x-2 cursor-pointer shadow-sm shadow-blue-500/20"
            >
              {loading ? (
                <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
              ) : (
                <>
                  <Search className="w-5 h-5" />
                  <span>Scan</span>
                </>
              )}
            </button>
          </div>
        </form>
      </div>

      {/* Error State */}
      <AnimatePresence>
        {error && (
          <motion.div 
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="w-full bg-[#EF4444]/10 text-[#EF4444] p-4 rounded-xl border border-[#EF4444]/20 text-center font-medium"
          >
            {error}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Results View */}
      <AnimatePresence mode="wait">
        {result && (
          <motion.div 
            key={result.url}
            initial={{ opacity: 0, scale: 0.98, y: 10 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            className="w-full bg-white dark:bg-slate-900 rounded-3xl border border-slate-200 dark:border-slate-800 overflow-hidden shadow-sm dark:shadow-2xl"
          >
            <div className="flex flex-col md:flex-row border-b border-slate-200 dark:border-slate-800">
              
              {/* Left Column: Meter & Verdict */}
              <div className="md:w-1/3 p-8 flex flex-col items-center justify-center border-b md:border-b-0 md:border-r border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950/50">
                <RiskMeter score={result.combined_risk_score} />
                <div className="mt-6 flex items-center space-x-2">
                  {result.combined_risk_score > 0.85 ? (
                    <ShieldAlert className="w-6 h-6 text-[#EF4444]" />
                  ) : result.combined_risk_score > 0.3 ? (
                    <AlertTriangle className="w-6 h-6 text-[#F59E0B]" />
                  ) : (
                    <ShieldCheck className="w-6 h-6 text-[#22C55E]" />
                  )}
                  <h2 className={cn("text-2xl font-bold uppercase tracking-wide", 
                    result.combined_risk_score > 0.85 ? "text-[#EF4444]" :
                    result.combined_risk_score > 0.3 ? "text-[#F59E0B]" : "text-[#22C55E]"
                  )}>
                    {result.combined_risk_score > 0.85 ? 'Malicious' : result.combined_risk_score > 0.3 ? 'Suspicious' : 'Safe'}
                  </h2>
                </div>
              </div>
              
              {/* Right Column: Details */}
              <div className="md:w-2/3 p-8 space-y-8">
                
                <div className="space-y-4">
                  <div>
                    <h3 className="text-sm font-medium text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-2">Analyzed Indicator</h3>
                    <div className="bg-slate-50 dark:bg-slate-950 p-4 rounded-xl border border-slate-200 dark:border-slate-800 font-mono text-sm text-blue-600 dark:text-blue-400 break-all">
                      {result.url}
                    </div>
                  </div>
                  
                  <div className="grid grid-cols-2 gap-4">
                    <div className="bg-slate-50 dark:bg-slate-950 p-4 rounded-xl border border-slate-200 dark:border-slate-800">
                      <p className="text-xs text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">Response Time</p>
                      <p className="font-medium text-slate-900 dark:text-slate-200">
                        {result.response_time_ms}ms {result.cached && <span className="text-blue-600 dark:text-blue-400 text-xs ml-1">(Cached)</span>}
                      </p>
                    </div>
                    <div className="bg-slate-50 dark:bg-slate-950 p-4 rounded-xl border border-slate-200 dark:border-slate-800">
                      <p className="text-xs text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">Engine Version</p>
                      <p className="font-medium text-slate-900 dark:text-slate-200">v{result.model_version}</p>
                    </div>
                  </div>
                </div>

                {result.top_factors && result.top_factors.length > 0 && (
                  <div>
                    <h3 className="text-sm font-medium text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-3">Key Detection Factors</h3>
                    <ul className="space-y-2">
                      {result.top_factors.map((f, i) => (
                        <motion.li 
                          initial={{ opacity: 0, x: -10 }}
                          animate={{ opacity: 1, x: 0 }}
                          transition={{ delay: 0.1 * i }}
                          key={i} 
                          className="flex justify-between items-center p-3 bg-slate-50 dark:bg-slate-950 rounded-lg border border-slate-200 dark:border-slate-800 text-sm"
                        >
                          <span className="font-medium text-slate-700 dark:text-slate-300">{f.feature.replace(/_/g, ' ')}</span>
                          <span className="text-blue-600 dark:text-blue-400 font-mono bg-blue-100 dark:bg-blue-500/10 px-2 py-0.5 rounded border border-blue-200 dark:border-transparent">{f.value.toFixed(2)}</span>
                        </motion.li>
                      ))}
                    </ul>
                  </div>
                )}

              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
