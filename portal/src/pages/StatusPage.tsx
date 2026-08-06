import { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Search, Clock, CheckCircle, XCircle } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

export default function StatusPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const initialId = searchParams.get('id') || '';
  
  const [reportId, setReportId] = useState(initialId);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState('');

  const fetchStatus = async (id: string) => {
    if (!id) return;
    setLoading(true);
    setError('');
    setResult(null);

    try {
      const res = await fetch(`http://localhost:8000/api/v1/reports/${id}`);
      if (!res.ok) {
        if (res.status === 404) throw new Error('Report not found. Please check the ID.');
        throw new Error('Failed to fetch status');
      }
      const data = await res.json();
      setResult(data);
      setSearchParams({ id });
    } catch (err: any) {
      setError(err.message || 'Something went wrong');
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    fetchStatus(reportId);
  };

  useEffect(() => {
    if (initialId) {
      fetchStatus(initialId);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <div className="flex flex-col items-center max-w-3xl mx-auto w-full space-y-12 py-10">
      
      {/* Header */}
      <div className="text-center space-y-4">
        <h1 className="text-4xl md:text-5xl font-extrabold tracking-tight text-[#F8FAFC]">
          Track <span className="text-[#3B82F6]">Status</span>
        </h1>
        <p className="text-lg text-[#CBD5E1] max-w-xl mx-auto">
          Enter your Report ID to check the current investigation status.
        </p>
      </div>

      {/* Search Form */}
      <form onSubmit={handleSearch} className="w-full bg-[#1E293B] backdrop-blur-xl p-2 rounded-2xl border border-[#334155] shadow-2xl">
        <div className="flex flex-col md:flex-row gap-2">
          <div className="flex-1 relative flex items-center">
            <span className="absolute left-5 font-bold text-[#3B82F6] pointer-events-none">#</span>
            <input
              type="number"
              required
              value={reportId}
              onChange={(e) => setReportId(e.target.value)}
              placeholder="Report ID (e.g., 1024)"
              className="w-full pl-10 pr-5 py-4 md:py-3 bg-[#0F172A] hover:bg-[#334155] border border-transparent rounded-xl focus:outline-none focus:border-[#3B82F6] focus:ring-1 focus:ring-[#3B82F6] text-[#CBD5E1] placeholder-[#94A3B8] transition-all font-mono"
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            className="px-8 py-4 md:py-3 bg-[#2563EB] text-[#FFFFFF] font-semibold rounded-xl hover:bg-[#1D4ED8] focus:ring-4 focus:ring-[#2563EB]/30 disabled:opacity-50 disabled:cursor-not-allowed transition-all flex items-center justify-center space-x-2 min-w-[120px] cursor-pointer"
          >
            {loading ? (
              <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
            ) : (
              <>
                <Search className="w-5 h-5" />
                <span>Track</span>
              </>
            )}
          </button>
        </div>
      </form>

      {/* Error Message */}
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

      {/* Result Card */}
      <AnimatePresence mode="wait">
        {result && (
          <motion.div 
            key={result.id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="w-full bg-[#1E293B] backdrop-blur-xl rounded-3xl border border-[#334155] overflow-hidden shadow-2xl"
          >
            <div className="p-6 border-b border-[#334155] flex justify-between items-center bg-[#0F172A]/50">
              <h2 className="text-xl font-bold text-[#F8FAFC] flex items-center space-x-2">
                <span>Report</span>
                <span className="text-[#3B82F6]">#{result.id}</span>
              </h2>
              <span className="text-sm text-[#94A3B8] font-mono">
                {new Date(result.created_at).toLocaleString()}
              </span>
            </div>
            
            <div className="p-8">
              <div className="flex flex-col sm:flex-row items-center sm:items-start space-y-4 sm:space-y-0 sm:space-x-6 text-center sm:text-left">
                
                {/* Status Icon Badge */}
                <div className="flex-shrink-0 relative">
                  <div className={`absolute inset-0 blur-xl opacity-30 rounded-full ${
                    result.status === 'pending' ? 'bg-[#F59E0B]' :
                    result.status === 'verified' ? 'bg-[#22C55E]' : 'bg-[#EF4444]'
                  }`} />
                  <div className={`relative w-20 h-20 rounded-2xl flex items-center justify-center border ${
                    result.status === 'pending' ? 'bg-[#F59E0B]/10 text-[#F59E0B] border-[#F59E0B]/20' :
                    result.status === 'verified' ? 'bg-[#22C55E]/10 text-[#22C55E] border-[#22C55E]/20' : 
                    'bg-[#EF4444]/10 text-[#EF4444] border-[#EF4444]/20'
                  }`}>
                    {result.status === 'pending' ? <Clock className="w-10 h-10" /> :
                     result.status === 'verified' ? <CheckCircle className="w-10 h-10" /> : 
                     <XCircle className="w-10 h-10" />}
                  </div>
                </div>

                {/* Status Text */}
                <div className="flex-1 flex flex-col justify-center py-2">
                  <p className="text-sm font-semibold text-[#94A3B8] uppercase tracking-widest mb-1">Current Status</p>
                  <h3 className={`text-4xl font-black uppercase tracking-tight ${
                    result.status === 'pending' ? 'text-[#F59E0B]' :
                    result.status === 'verified' ? 'text-[#22C55E]' : 'text-[#EF4444]'
                  }`}>
                    {result.status}
                  </h3>
                </div>
              </div>

              {/* Detail Grid */}
              <div className="mt-10 grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="p-5 bg-[#0F172A] rounded-2xl border border-[#334155]">
                  <p className="text-xs text-[#94A3B8] uppercase tracking-widest font-semibold mb-2">Indicator Type</p>
                  <div className="inline-block bg-[#3B82F6]/10 px-3 py-1 rounded-lg">
                    <p className="font-medium text-[#3B82F6] capitalize">{result.report_type}</p>
                  </div>
                </div>
                <div className="p-5 bg-[#0F172A] rounded-2xl border border-[#334155] overflow-hidden">
                  <p className="text-xs text-[#94A3B8] uppercase tracking-widest font-semibold mb-2">Target Indicator</p>
                  <p className="font-mono text-sm text-[#CBD5E1] truncate" title={result.url}>{result.url}</p>
                </div>
              </div>
              
              {result.description && (
                <div className="mt-4 p-5 bg-[#0F172A] rounded-2xl border border-[#334155]">
                  <p className="text-xs text-[#94A3B8] uppercase tracking-widest font-semibold mb-2">Description</p>
                  <p className="text-[#CBD5E1] text-sm leading-relaxed">{result.description}</p>
                </div>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
