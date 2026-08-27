import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell, ReferenceLine } from 'recharts';
import { Activity, ShieldAlert, CheckCircle2, AlertTriangle, Lightbulb, PieChart, Layers, BarChart3, FileText } from 'lucide-react';

const COLORS = ['#3b82f6', '#60a5fa', '#93c5fd', '#bfdbfe', '#2563eb', '#1d4ed8', '#1e40af'];

const MetricCard = ({ title, value, status, subtitle, delay = 0 }) => (
  <motion.div 
    initial={{ opacity: 0, y: 10 }}
    animate={{ opacity: 1, y: 0 }}
    transition={{ delay, duration: 0.3 }}
    className="bg-white p-6 rounded-2xl shadow-sm border border-slate-200 hover:shadow-md transition-shadow"
  >
    <h4 className="text-xs font-bold text-slate-500 uppercase tracking-wider mb-2">{title}</h4>
    <div className="flex items-end justify-between">
      <span className="text-4xl font-black text-slate-900 font-mono tracking-tighter">{value}</span>
      {status === 'success' && <span className="bg-green-100 text-green-700 px-2.5 py-1 rounded-md text-xs font-bold">Stable</span>}
      {status === 'warning' && <span className="bg-amber-100 text-amber-700 px-2.5 py-1 rounded-md text-xs font-bold">Attention</span>}
      {status === 'danger' && <span className="bg-red-100 text-red-700 px-2.5 py-1 rounded-md text-xs font-bold">Critical</span>}
    </div>
    {subtitle && <p className="text-sm text-slate-500 mt-3 font-medium">{subtitle}</p>}
  </motion.div>
);

export default function Dashboard({ data }) {
  const [activeTab, setActiveTab] = useState('summary');
  
  const { stats, pairwise, recommendations } = data;
  
  const totalBatches = stats.length;
  const totalObs = stats.reduce((sum, s) => sum + s.Count, 0);
  const sigDiffs = pairwise.filter(p => p.is_significant).length;
  
  const sortedStats = [...stats].sort((a, b) => b.Variance - a.Variance);
  const highestVar = sortedStats[0];
  const lowestVar = sortedStats[sortedStats.length - 1];

  const tabs = [
    { id: 'summary', name: 'Executive Summary', icon: <FileText size={18} /> },
    { id: 'variance', name: 'Variance Distribution', icon: <BarChart3 size={18} /> },
    { id: 'ftest', name: 'F-Test Matrix', icon: <Layers size={18} /> }
  ];

  return (
    <div className="flex flex-col md:flex-row gap-8 max-w-7xl mx-auto p-4 md:p-8">
      {/* Sidebar Navigation */}
      <div className="w-full md:w-64 shrink-0">
        <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-4 sticky top-24">
          <h3 className="text-xs font-bold text-slate-400 uppercase tracking-wider mb-4 px-3">Dashboard Views</h3>
          <nav className="space-y-1">
            {tabs.map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-semibold transition-all ${
                  activeTab === tab.id 
                    ? 'bg-blue-50 text-blue-700' 
                    : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
                }`}
              >
                {tab.icon}
                {tab.name}
              </button>
            ))}
          </nav>
        </div>
      </div>

      {/* Main Content Area */}
      <div className="flex-1 min-w-0">
        <AnimatePresence mode="wait">
          {activeTab === 'summary' && (
            <motion.div key="summary" initial={{ opacity: 0, x: 10 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -10 }} className="space-y-6">
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <MetricCard title="Total Batches" value={totalBatches} delay={0.1} />
                <MetricCard title="Observations" value={totalObs} delay={0.15} />
                <MetricCard 
                  title="Sig. Variances" 
                  value={sigDiffs} 
                  status={sigDiffs > 0 ? 'warning' : 'success'} 
                  subtitle={sigDiffs > 0 ? "Requires review" : "All batches stable"}
                  delay={0.2} 
                />
                <MetricCard 
                  title="Max Variance" 
                  value={highestVar.Variance.toFixed(2)} 
                  subtitle={`Batch ${highestVar.Batch}`}
                  status="danger"
                  delay={0.25} 
                />
              </div>

              <div className="bg-slate-900 text-white p-8 rounded-2xl shadow-xl shadow-blue-900/10">
                <h3 className="text-xl font-bold mb-6 flex items-center gap-2">
                  <Activity className="text-blue-400" /> Automated Quality Analysis
                </h3>
                
                <div className="space-y-4">
                  <div className="p-4 bg-white/10 rounded-xl backdrop-blur-sm border border-white/10">
                    <p className="text-slate-300 text-sm leading-relaxed">
                      We analyzed <strong className="text-white">{totalBatches} batches</strong> consisting of <strong className="text-white">{totalObs} total measurements</strong>. The variance ratio between the worst performer ({highestVar.Batch}) and the benchmark ({lowestVar.Batch}) is <strong className="text-white">{(highestVar.Variance / lowestVar.Variance).toFixed(2)}x</strong>.
                    </p>
                  </div>
                  
                  <div className={`p-4 rounded-xl backdrop-blur-sm border ${sigDiffs > 0 ? 'bg-red-500/20 border-red-500/30' : 'bg-green-500/20 border-green-500/30'}`}>
                    <p className="text-sm leading-relaxed font-medium">
                      {sigDiffs > 0 
                        ? `⚠️ Discovered ${sigDiffs} statistically significant variance deviations. Production stability is currently compromised.`
                        : `✅ All batches demonstrate statistically identical variance. Process is highly stable.`
                      }
                    </p>
                  </div>
                </div>
              </div>

              <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-200">
                <h3 className="text-lg font-bold mb-4">Strategic Recommendations</h3>
                <ul className="space-y-3">
                  {recommendations.map((rec, i) => (
                    <li key={i} className="flex gap-3 text-sm text-slate-600">
                      <div className="shrink-0 w-6 h-6 rounded-full bg-blue-100 text-blue-600 flex items-center justify-center font-bold text-xs mt-0.5">
                        {i+1}
                      </div>
                      <span className="leading-relaxed">{rec}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </motion.div>
          )}

          {activeTab === 'variance' && (
            <motion.div key="variance" initial={{ opacity: 0, x: 10 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -10 }} className="space-y-6">
              <div className="bg-white p-8 rounded-2xl shadow-sm border border-slate-200">
                <div className="mb-6">
                  <h3 className="text-xl font-bold">Variance Overview</h3>
                  <p className="text-slate-500 font-medium">Sample variance (ddof=1) across production batches</p>
                </div>
                
                <div className="h-[400px] w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={stats} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
                      <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                      <XAxis dataKey="Batch" axisLine={false} tickLine={false} tick={{fill: '#64748b', fontWeight: 500}} />
                      <YAxis axisLine={false} tickLine={false} tick={{fill: '#64748b', fontWeight: 500}} />
                      <Tooltip 
                        cursor={{fill: '#f1f5f9'}}
                        contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
                      />
                      <ReferenceLine y={lowestVar.Variance} stroke="#22c55e" strokeDasharray="3 3" label={{position: 'top', value: 'Benchmark', fill: '#22c55e', fontSize: 12, fontWeight: 'bold'}} />
                      <Bar dataKey="Variance" radius={[6, 6, 0, 0]} maxBarSize={60}>
                        {stats.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={entry.Batch === highestVar.Batch ? '#ef4444' : COLORS[index % COLORS.length]} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
                
                <div className="mt-6 flex items-start gap-4 p-4 bg-slate-50 rounded-xl border border-slate-100">
                  <Lightbulb className="text-amber-500 shrink-0 mt-0.5" />
                  <div>
                    <h4 className="font-bold text-sm mb-1 text-slate-900">Presenter Note</h4>
                    <p className="text-sm text-slate-600 leading-relaxed">
                      Batch <strong>{highestVar.Batch}</strong> exhibits the highest variance, marked in red. It is <strong>{(highestVar.Variance / lowestVar.Variance).toFixed(1)}x</strong> higher than our most stable run (Batch {lowestVar.Batch}).
                    </p>
                  </div>
                </div>
              </div>

              {/* Data Table */}
              <div className="bg-white rounded-2xl shadow-sm border border-slate-200 overflow-hidden">
                <div className="p-6 border-b border-slate-100">
                  <h3 className="text-xl font-bold">Descriptive Statistics</h3>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-sm">
                    <thead className="bg-slate-50 text-slate-500 uppercase font-bold text-xs">
                      <tr>
                        <th className="px-6 py-4">Batch</th>
                        <th className="px-6 py-4">N</th>
                        <th className="px-6 py-4">Mean</th>
                        <th className="px-6 py-4">Variance</th>
                        <th className="px-6 py-4">Std Dev</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {stats.map((s, i) => (
                        <tr key={i} className="hover:bg-slate-50 transition-colors">
                          <td className="px-6 py-4 font-semibold text-slate-700">{s.Batch}</td>
                          <td className="px-6 py-4 text-slate-600">{s.Count}</td>
                          <td className="px-6 py-4 font-mono">{s.Mean.toFixed(3)}</td>
                          <td className="px-6 py-4 font-mono font-bold text-blue-600">{s.Variance.toFixed(4)}</td>
                          <td className="px-6 py-4 font-mono">{s.Std_Dev.toFixed(4)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </motion.div>
          )}

          {activeTab === 'ftest' && (
            <motion.div key="ftest" initial={{ opacity: 0, x: 10 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -10 }} className="space-y-6">
              <div className="bg-white rounded-2xl shadow-sm border border-slate-200 overflow-hidden">
                <div className="p-6 border-b border-slate-100 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                  <div>
                    <h3 className="text-xl font-bold">F-Test Significance Matrix</h3>
                    <p className="text-slate-500 font-medium mt-1">Cross-comparing all batches at α=0.05</p>
                  </div>
                  <div className="bg-amber-50 border border-amber-100 text-amber-800 text-xs px-3 py-2 rounded-lg font-medium flex items-center gap-2">
                    <AlertTriangle size={14} /> Significant = Bad
                  </div>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-sm">
                    <thead className="bg-slate-50 text-slate-500 uppercase font-bold text-xs">
                      <tr>
                        <th className="px-6 py-4">Comparison</th>
                        <th className="px-6 py-4">F-Stat</th>
                        <th className="px-6 py-4">P-Value</th>
                        <th className="px-6 py-4">Result</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {pairwise.map((p, i) => (
                        <tr key={i} className="hover:bg-slate-50 transition-colors">
                          <td className="px-6 py-4 font-semibold text-slate-700">{p.name1} vs {p.name2}</td>
                          <td className="px-6 py-4 font-mono">{p.f_stat.toFixed(4)}</td>
                          <td className="px-6 py-4 font-mono">{p.p_value.toExponential(3)}</td>
                          <td className="px-6 py-4">
                            {p.is_significant ? (
                              <span className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-md text-xs font-bold bg-red-100 text-red-700">
                                <AlertTriangle size={12} /> Significant Variance
                              </span>
                            ) : (
                              <span className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-md text-xs font-bold bg-green-100 text-green-700">
                                <CheckCircle2 size={12} /> Stable / Indistinguishable
                              </span>
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
}
