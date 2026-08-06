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
        <h1 className="text-4xl md:text-5xl font-extrabold tracking-tight text-[#F8FAFC]">
          Threat Intelligence <span className="text-[#3B82F6]">Lookup</span>
        </h1>
        <p className="text-lg text-[#CBD5E1] max-w-xl mx-auto">
          Scan URLs, emails, or crypto wallets against the PhishShield detection engine and signature database.
        </p>
      </div>

      {/* Search Form */}
      <div className="w-full relative group">
        <div className="absolute -inset-1 bg-gradient-to-r from-[#2563EB] to-[#3B82F6] rounded-2xl blur opacity-25 group-hover:opacity-40 transition duration-1000 group-hover:duration-200 pointer-events-none -z-10"></div>
        <form onSubmit={handleLookup} className="relative bg-[#1E293B] backdrop-blur-xl p-2 rounded-2xl border border-[#334155] shadow-2xl z-10">
          <div className="flex flex-col md:flex-row gap-2">
            <select
              value={type}
              onChange={(e) => setType(e.target.value)}
              className="px-4 py-4 md:py-3 bg-[#0F172A] hover:bg-[#334155] border border-transparent rounded-xl focus:outline-none focus:border-[#3B82F6] focus:ring-1 focus:ring-[#3B82F6] font-medium text-[#CBD5E1] min-w-[120px] transition-all cursor-pointer"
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
              className="flex-1 px-5 py-4 md:py-3 bg-[#0F172A] hover:bg-[#334155] border border-transparent rounded-xl focus:outline-none focus:border-[#3B82F6] focus:ring-1 focus:ring-[#3B82F6] text-[#CBD5E1] placeholder-[#94A3B8] transition-all font-mono"
            />
            
            <button
              type="submit"
              disabled={loading}
              className="px-8 py-4 md:py-3 bg-[#2563EB] text-[#FFFFFF] font-semibold rounded-xl hover:bg-[#1D4ED8] focus:ring-4 focus:ring-[#2563EB]/30 disabled:opacity-50 disabled:cursor-not-allowed transition-all flex items-center justify-center space-x-2 cursor-pointer"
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
            initial={{ opacity: 0, scale: 0.95, y: 20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            className="w-full bg-[#1E293B] backdrop-blur-xl rounded-3xl border border-[#334155] overflow-hidden shadow-2xl"
          >
            <div className="flex flex-col md:flex-row border-b border-[#334155]">
              
              {/* Left Column: Meter & Verdict */}
              <div className="md:w-1/3 p-8 flex flex-col items-center justify-center border-b md:border-b-0 md:border-r border-[#334155] bg-[#0F172A]/50">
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
                    <h3 className="text-sm font-medium text-[#94A3B8] uppercase tracking-wider mb-2">Analyzed Indicator</h3>
                    <div className="bg-[#0F172A] p-4 rounded-xl border border-[#334155] font-mono text-sm text-[#3B82F6] break-all">
                      {result.url}
                    </div>
                  </div>
                  
                  <div className="grid grid-cols-2 gap-4">
                    <div className="bg-[#0F172A] p-4 rounded-xl border border-[#334155]">
                      <p className="text-xs text-[#94A3B8] uppercase tracking-wider mb-1">Response Time</p>
                      <p className="font-medium text-[#CBD5E1]">
                        {result.response_time_ms}ms {result.cached && <span className="text-[#3B82F6] text-xs ml-1">(Cached)</span>}
                      </p>
                    </div>
                    <div className="bg-[#0F172A] p-4 rounded-xl border border-[#334155]">
                      <p className="text-xs text-[#94A3B8] uppercase tracking-wider mb-1">Engine Version</p>
                      <p className="font-medium text-[#CBD5E1]">v{result.model_version}</p>
                    </div>
                  </div>
                </div>

                {result.top_factors && result.top_factors.length > 0 && (
                  <div>
                    <h3 className="text-sm font-medium text-[#94A3B8] uppercase tracking-wider mb-3">Key Detection Factors</h3>
                    <ul className="space-y-2">
                      {result.top_factors.map((f, i) => (
                        <motion.li 
                          initial={{ opacity: 0, x: -10 }}
                          animate={{ opacity: 1, x: 0 }}
                          transition={{ delay: 0.1 * i }}
                          key={i} 
                          className="flex justify-between items-center p-3 bg-[#0F172A] rounded-lg border border-[#334155] text-sm"
                        >
                          <span className="font-medium text-[#CBD5E1]">{f.feature.replace(/_/g, ' ')}</span>
                          <span className="text-[#3B82F6] font-mono bg-[#3B82F6]/10 px-2 py-0.5 rounded">{f.value.toFixed(2)}</span>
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
