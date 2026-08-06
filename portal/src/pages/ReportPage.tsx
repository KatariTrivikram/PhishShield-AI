import { useState } from 'react';
import { CheckCircle, ArrowRight, ShieldAlert } from 'lucide-react';
import { Link } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';

export default function ReportPage() {
  const [formData, setFormData] = useState({
    report_type: 'url',
    url: '',
    description: '',
    reporter_contact: ''
  });
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setResult(null);

    try {
      const res = await fetch('http://localhost:8000/api/v1/reports', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData),
      });
      if (!res.ok) throw new Error('Failed to submit report');
      const data = await res.json();
      setResult(data);
    } catch (err: any) {
      setError(err.message || 'Something went wrong. Backend might be unreachable.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col items-center max-w-3xl mx-auto w-full space-y-12 py-10">
      <div className="text-center space-y-4">
        <h1 className="text-4xl md:text-5xl font-extrabold tracking-tight text-[#F8FAFC]">
          Report an <span className="text-[#EF4444]">Incident</span>
        </h1>
        <p className="text-lg text-[#CBD5E1] max-w-xl mx-auto">
          Submit malicious URLs, phishing emails, or scam wallets for investigation and auto-analysis.
        </p>
      </div>

      <AnimatePresence mode="wait">
        {result ? (
          <motion.div 
            key="success"
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            className="w-full bg-[#1E293B] backdrop-blur-xl p-8 rounded-3xl border border-[#22C55E]/30 text-center space-y-8 shadow-2xl relative overflow-hidden"
          >
            <div className="absolute -inset-2 bg-gradient-to-b from-[#22C55E]/10 to-transparent blur-xl pointer-events-none" />
            
            <div className="relative">
              <div className="w-24 h-24 bg-[#22C55E]/10 rounded-full flex items-center justify-center mx-auto text-[#22C55E] border border-[#22C55E]/20 mb-6">
                <CheckCircle className="w-12 h-12" />
              </div>
              <h2 className="text-3xl font-bold text-[#F8FAFC] mb-2">Report Submitted</h2>
              <p className="text-[#CBD5E1]">Thank you for helping secure the community.</p>
            </div>
            
            <div className="bg-[#0F172A] p-6 rounded-2xl border border-[#334155] text-left space-y-4">
              <div className="flex justify-between items-center pb-4 border-b border-[#334155]">
                <span className="text-[#94A3B8] font-medium">Report ID</span>
                <span className="font-mono text-xl font-bold text-[#3B82F6]">#{result.id}</span>
              </div>
              <div className="flex justify-between items-center pb-4 border-b border-[#334155]">
                <span className="text-[#94A3B8] font-medium">Status</span>
                <span className="uppercase tracking-wider text-xs font-bold text-[#F59E0B] bg-[#F59E0B]/10 px-3 py-1 rounded-full">
                  {result.status}
                </span>
              </div>
              {result.risk_score !== undefined && (
                <div className="flex justify-between items-center">
                  <span className="text-[#94A3B8] font-medium">Auto-Analysis Risk</span>
                  <span className={`text-xl font-bold ${result.risk_score > 0.85 ? 'text-[#EF4444]' : 'text-[#F8FAFC]'}`}>
                    {Math.round(result.risk_score * 100)}%
                  </span>
                </div>
              )}
            </div>

            <div className="pt-4 flex flex-col sm:flex-row justify-center gap-4 relative z-10">
              <button 
                onClick={() => {
                  setResult(null);
                  setFormData({...formData, url: '', description: ''});
                }} 
                className="px-6 py-3 border border-[#3B82F6] text-[#3B82F6] bg-transparent font-medium rounded-xl hover:bg-[#3B82F6]/10 transition-colors"
              >
                Submit Another
              </button>
              <Link 
                to={`/status?id=${result.id}`} 
                className="px-6 py-3 bg-[#2563EB] text-[#FFFFFF] font-medium rounded-xl hover:bg-[#1D4ED8] transition-colors flex items-center justify-center space-x-2"
              >
                <span>Track Status</span>
                <ArrowRight className="w-4 h-4" />
              </Link>
            </div>
          </motion.div>
        ) : (
          <motion.form 
            key="form"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onSubmit={handleSubmit} 
            className="w-full bg-[#1E293B] backdrop-blur-xl p-8 rounded-3xl border border-[#334155] shadow-2xl space-y-6"
          >
            {error && (
              <div className="bg-[#EF4444]/10 text-[#EF4444] p-4 rounded-xl border border-[#EF4444]/20 text-sm font-medium">
                {error}
              </div>
            )}

            <div className="space-y-5">
              <div>
                <label className="block text-sm font-medium text-[#CBD5E1] mb-2">Indicator Type</label>
                <div className="grid grid-cols-3 gap-2">
                  {['url', 'email', 'wallet'].map(t => (
                    <button
                      key={t}
                      type="button"
                      onClick={() => setFormData({...formData, report_type: t})}
                      className={`py-3 rounded-xl border font-medium text-sm transition-colors capitalize cursor-pointer ${
                        formData.report_type === t 
                        ? 'bg-[#2563EB] border-[#2563EB] text-[#FFFFFF] shadow-lg' 
                        : 'bg-[#0F172A] border-transparent text-[#CBD5E1] hover:bg-[#334155] hover:text-[#FFFFFF]'
                      }`}
                    >
                      {t}
                    </button>
                  ))}
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-[#CBD5E1] mb-2">Indicator Value <span className="text-[#EF4444]">*</span></label>
                <input
                  type="text"
                  required
                  value={formData.url}
                  onChange={(e) => setFormData({...formData, url: e.target.value})}
                  placeholder="https://... or 0x..."
                  className="w-full px-5 py-4 bg-[#0F172A] hover:bg-[#334155] border border-[#334155] rounded-xl focus:outline-none focus:border-[#3B82F6] focus:ring-1 focus:ring-[#3B82F6] text-[#CBD5E1] placeholder-[#94A3B8] transition-all font-mono"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-[#CBD5E1] mb-2">Description (Optional)</label>
                <textarea
                  value={formData.description}
                  onChange={(e) => setFormData({...formData, description: e.target.value})}
                  placeholder="Provide context on how you encountered this threat..."
                  rows={4}
                  className="w-full px-5 py-4 bg-[#0F172A] hover:bg-[#334155] border border-[#334155] rounded-xl focus:outline-none focus:border-[#3B82F6] focus:ring-1 focus:ring-[#3B82F6] text-[#CBD5E1] placeholder-[#94A3B8] transition-all resize-none"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-[#CBD5E1] mb-2">Contact Email (Optional)</label>
                <input
                  type="email"
                  value={formData.reporter_contact}
                  onChange={(e) => setFormData({...formData, reporter_contact: e.target.value})}
                  placeholder="For updates on this report"
                  className="w-full px-5 py-4 bg-[#0F172A] hover:bg-[#334155] border border-[#334155] rounded-xl focus:outline-none focus:border-[#3B82F6] focus:ring-1 focus:ring-[#3B82F6] text-[#CBD5E1] placeholder-[#94A3B8] transition-all"
                />
              </div>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full py-4 bg-[#2563EB] text-[#FFFFFF] font-bold rounded-xl hover:bg-[#1D4ED8] focus:ring-4 focus:ring-[#2563EB]/30 disabled:opacity-50 disabled:cursor-not-allowed transition-all flex justify-center items-center space-x-2 cursor-pointer shadow-lg shadow-[#2563EB]/20"
            >
              {loading ? (
                <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
              ) : (
                <>
                  <ShieldAlert className="w-5 h-5" />
                  <span>Submit Report</span>
                </>
              )}
            </button>
          </motion.form>
        )}
      </AnimatePresence>
    </div>
  );
}
