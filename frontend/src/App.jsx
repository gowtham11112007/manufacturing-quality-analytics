import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { UploadCloud, FileSpreadsheet, Activity, ChevronRight, BarChart3, Presentation } from 'lucide-react';
import axios from 'axios';
import Dashboard from './Dashboard';

function App() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const [selectedDataset, setSelectedDataset] = useState('steel');
  const datasets = [
    { id: 'steel', name: 'Steel Tensile Strength' },
    { id: 'pharma', name: 'Pharmaceutical Pill Weight' },
    { id: 'wafer', name: 'Semiconductor Wafer Thickness' },
    { id: 'battery', name: 'Battery Output Voltage' },
    { id: 'plastic', name: 'Plastic Molding Tolerance' }
  ];

  const loadSampleData = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await axios.get(`http://127.0.0.1:8000/api/sample?dataset_name=${selectedDataset}`);
      
      const formData = new FormData();
      formData.append('raw_csv', response.data.raw_csv);
      formData.append('batch_col', 'Batch');
      formData.append('measurement_col', 'Measurement');
      
      const analysis = await axios.post('http://127.0.0.1:8000/api/analyze', formData);
      setData(analysis.data);
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    }
    setLoading(false);
  };

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    
    setLoading(true);
    setError(null);
    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('batch_col', 'Batch');
      formData.append('measurement_col', 'Measurement');
      
      const analysis = await axios.post('http://127.0.0.1:8000/api/analyze', formData);
      setData(analysis.data);
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    }
    setLoading(false);
  };

  return (
    <div className="min-h-screen bg-slate-50 font-sans text-slate-900">
      
      <header className="bg-white border-b border-slate-200 px-8 py-4 flex items-center justify-between sticky top-0 z-50 shadow-sm">
        <div className="flex items-center gap-4">
          <div className="w-10 h-10 bg-blue-600 rounded-xl flex items-center justify-center text-white font-bold text-xl shadow-md shadow-blue-200">
            F
          </div>
          <div>
            <h1 className="text-xl font-bold leading-tight tracking-tight">Manufacturing Quality Analytics</h1>
            <p className="text-sm text-slate-500 font-medium">Snedecor's F-Test Executive Dashboard</p>
          </div>
        </div>
        {data && (
          <button 
            onClick={() => setData(null)}
            className="text-sm bg-slate-100 hover:bg-slate-200 text-slate-700 px-4 py-2 rounded-lg font-medium transition-colors"
          >
            New Analysis
          </button>
        )}
      </header>

      <main className="max-w-[1600px] mx-auto w-full">
        <AnimatePresence mode="wait">
          {!data ? (
            <motion.div 
              key="upload"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.95 }}
              className="max-w-2xl mx-auto mt-20 p-8"
            >
              <div className="text-center mb-10">
                <h2 className="text-3xl font-bold mb-4 tracking-tight">Analyze Process Stability</h2>
                <p className="text-slate-500 text-lg">Upload your manufacturing batch dataset to instantly generate presentation-ready statistics, variance charts, and pairwise significance tests.</p>
              </div>

              {error && (
                <motion.div initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: 'auto' }} className="bg-red-50 text-red-600 p-4 rounded-xl mb-6 font-medium border border-red-100 flex items-center gap-3">
                  <Activity size={20} /> {error}
                </motion.div>
              )}

              <div className="bg-white p-10 rounded-2xl shadow-sm border border-slate-200 text-center relative overflow-hidden group hover:border-blue-400 hover:shadow-md transition-all">
                <input 
                  type="file" 
                  accept=".csv,.xlsx"
                  className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-10"
                  onChange={handleFileUpload}
                  disabled={loading}
                />
                
                <div className="flex flex-col items-center gap-4">
                  <div className="w-20 h-20 bg-blue-50 text-blue-600 rounded-full flex items-center justify-center group-hover:scale-110 group-hover:bg-blue-100 transition-all duration-300">
                    <UploadCloud size={40} />
                  </div>
                  <div>
                    <h3 className="text-xl font-semibold mb-1">Drag & Drop or Click to Upload</h3>
                    <p className="text-slate-500">Supports CSV and Excel files. Must contain 'Batch' and 'Measurement' columns.</p>
                  </div>
                  
                  <div className="mt-4 px-6 py-2.5 bg-slate-900 text-white rounded-full font-medium shadow-md group-hover:bg-blue-600 transition-colors pointer-events-none">
                    {loading ? "Analyzing..." : "Select Dataset"}
                  </div>
                </div>
              </div>

              <div className="mt-12 flex items-center gap-4">
                <div className="h-px bg-slate-200 flex-1"></div>
                <span className="text-slate-400 font-medium text-sm tracking-widest uppercase">OR USE A DEMO</span>
                <div className="h-px bg-slate-200 flex-1"></div>
              </div>

              <div className="mt-8 bg-white p-6 rounded-2xl border border-slate-200 shadow-sm flex flex-col sm:flex-row items-center gap-4">
                <div className="flex-1 w-full">
                  <label className="block text-xs font-bold text-slate-500 uppercase tracking-wider mb-2">Select Industry Example</label>
                  <select 
                    value={selectedDataset} 
                    onChange={(e) => setSelectedDataset(e.target.value)}
                    className="w-full bg-slate-50 border border-slate-200 text-slate-900 text-sm rounded-xl focus:ring-blue-500 focus:border-blue-500 block p-3 font-medium outline-none"
                    disabled={loading}
                  >
                    {datasets.map(d => <option key={d.id} value={d.id}>{d.name}</option>)}
                  </select>
                </div>
                <button 
                  onClick={loadSampleData}
                  disabled={loading}
                  className="w-full sm:w-auto flex-shrink-0 mt-6 sm:mt-0 inline-flex justify-center items-center gap-2 bg-blue-50 text-blue-700 font-bold hover:bg-blue-100 px-6 py-3 rounded-xl transition-colors disabled:opacity-50"
                >
                  <FileSpreadsheet size={18} />
                  {loading ? "Loading..." : "Load Demo"}
                </button>
              </div>

            </motion.div>
          ) : (
            <motion.div 
              key="dashboard"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="w-full"
            >
              <Dashboard data={data} />
            </motion.div>
          )}
        </AnimatePresence>
      </main>
    </div>
  );
}

export default App;
