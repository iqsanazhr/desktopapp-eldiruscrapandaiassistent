import { useState, useEffect, useRef } from 'react';
import { LayoutDashboard, Calendar, Settings, Bot, RefreshCw, X, FileText, Clock, Send, Save, Eye, EyeOff, ChevronLeft, ChevronRight, Bell } from 'lucide-react';
import eldiruLogo from './assets/eldiru.png';

function App() {
  const [courses, setCourses] = useState([]);
  const [filter, setFilter] = useState('Semua');
  const [isLoading, setIsLoading] = useState(true);
  const [selectedAssign, setSelectedAssign] = useState(null);
  const [activeTab, setActiveTab] = useState('Dashboard');

  // Calendar States
  const [currentMonth, setCurrentMonth] = useState(new Date());
  const [selectedDate, setSelectedDate] = useState(new Date());

  // AI Chat States
  const [chatHistory, setChatHistory] = useState([{role: 'ai', text: 'Halo! Saya asisten pintar EldiruKu. Ada tugas atau materi yang bisa saya bantu hari ini?'}]);
  const [chatInput, setChatInput] = useState('');
  const [isAiLoading, setIsAiLoading] = useState(false);
  const chatEndRef = useRef(null);

  // Settings States
  const [settings, setSettings] = useState({ username: '', password: '', gemini: '' });
  const [showPassword, setShowPassword] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [saveMsg, setSaveMsg] = useState('');

  useEffect(() => {
    const loadData = async () => {
      if (window.pywebview && window.pywebview.api) {
        try {
          const res = await window.pywebview.api.get_courses();
          if (res.status === 'ok') setCourses(res.data);
        } catch(e) {
          console.error(e);
        } finally {
          setIsLoading(false);
        }
      }
    };
    if (window.pywebview) {
      loadData();
    } else {
      window.addEventListener('pywebviewready', loadData);
      setTimeout(() => { if(isLoading) setIsLoading(false) }, 2000);
    }
  }, []);

  // Fetch Settings when tab changes to Pengaturan
  useEffect(() => {
    if (activeTab === 'Pengaturan' && window.pywebview) {
      window.pywebview.api.get_settings().then(res => {
        if (res.status === 'ok') setSettings(res.data);
      });
    }
  }, [activeTab]);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [chatHistory]);

  const handleSync = async () => {
    setIsLoading(true);
    if (window.pywebview) {
      await window.pywebview.api.sync_data();
      const res = await window.pywebview.api.get_courses();
      if (res.status === 'ok') setCourses(res.data);
    }
    setIsLoading(false);
  };

  const handleSaveSettings = async (e) => {
    e.preventDefault();
    setIsSaving(true);
    setSaveMsg('');
    if (window.pywebview) {
      const res = await window.pywebview.api.save_settings(settings);
      if (res.status === 'ok') {
        setSaveMsg('Pengaturan berhasil disimpan!');
        setTimeout(() => setSaveMsg(''), 3000);
      } else {
        setSaveMsg('Gagal: ' + res.message);
      }
    }
    setIsSaving(false);
  };

  const handleSendChat = async (e) => {
    e.preventDefault();
    if (!chatInput.trim() || isAiLoading) return;
    
    const userMsg = chatInput;
    setChatInput('');
    setChatHistory(prev => [...prev, {role: 'user', text: userMsg}]);
    setIsAiLoading(true);
    
    if (window.pywebview) {
      const res = await window.pywebview.api.ai_chat(userMsg);
      if (res.status === 'ok') {
        setChatHistory(prev => [...prev, {role: 'ai', text: res.data}]);
      } else {
        setChatHistory(prev => [...prev, {role: 'ai', text: 'Error: ' + res.message}]);
      }
    } else {
      setTimeout(() => {
        setChatHistory(prev => [...prev, {role: 'ai', text: 'Simulasi jawaban AI (Jalankan via EXE untuk koneksi Gemini asli).'}]);
      }, 1000);
    }
    setIsAiLoading(false);
  };

  const getStatusCategory = (due, subStatus) => {
    const s = (subStatus || "").toLowerCase();
    if (s.includes('submitted') || s.includes('dikumpulkan')) return 'Selesai';
    if (s.includes('overdue') || s.includes('terlambat')) return 'Tenggat';
    
    if (due && due !== 'Tidak ada tenggat' && due !== '-') {
      try {
        let parseStr = due.replace(',', '').replace('[Estimasi] ', '');
        const d = new Date(parseStr);
        const diff = (d - new Date()) / (1000 * 60 * 60 * 24);
        if (diff < 0) return 'Tenggat';
        if (diff <= 3) return 'Bahaya';
        return 'Aman';
      } catch(e) {}
      return 'Aman';
    }
    return 'Aman';
  };

  let allAssignments = [];
  courses.forEach(c => {
    (c.assignments || []).forEach(a => {
      allAssignments.push({ ...a, courseName: c.name, cat: getStatusCategory(a.due_date, a.submission_status) });
    });
  });

  // macOS Calendar Helpers
  const nextMonth = () => setCurrentMonth(new Date(currentMonth.getFullYear(), currentMonth.getMonth() + 1, 1));
  const prevMonth = () => setCurrentMonth(new Date(currentMonth.getFullYear(), currentMonth.getMonth() - 1, 1));
  
  const getDaysInMonth = (date) => new Date(date.getFullYear(), date.getMonth() + 1, 0).getDate();
  const getFirstDayOfMonth = (date) => new Date(date.getFullYear(), date.getMonth(), 1).getDay();

  const daysInMonth = getDaysInMonth(currentMonth);
  const firstDay = getFirstDayOfMonth(currentMonth);
  
  const getLocalDateStr = (d) => {
    const year = d.getFullYear();
    const month = String(d.getMonth() + 1).padStart(2, '0');
    const day = String(d.getDate()).padStart(2, '0');
    return `${year}-${month}-${day}`;
  };

  const assignmentsByDate = {};
  allAssignments.forEach(a => {
    if (a.due_date && a.due_date !== 'Tidak ada tenggat' && a.due_date !== '-') {
      try {
        let parseStr = a.due_date.replace(',', '').replace('[Estimasi] ', '');
        let d = new Date(parseStr);
        if (isNaN(d.getTime())) return;
        const dateStr = getLocalDateStr(d);
        if (!assignmentsByDate[dateStr]) assignmentsByDate[dateStr] = [];
        assignmentsByDate[dateStr].push(a);
      } catch(e) {}
    }
  });

  const selectedDateStr = getLocalDateStr(selectedDate);
  const selectedAssignments = assignmentsByDate[selectedDateStr] || [];

  if (filter !== 'Semua') {
    allAssignments = allAssignments.filter(a => a.cat === filter);
  }

  const renderBadge = (cat) => {
    if (cat === 'Selesai') return <span className="bg-mac-green/20 text-mac-green px-3 py-1 rounded-full text-xs font-bold border border-mac-green/30">✓ Selesai</span>;
    if (cat === 'Tenggat') return <span className="bg-mac-red/20 text-mac-red px-3 py-1 rounded-full text-xs font-bold border border-mac-red/30">! Tenggat</span>;
    if (cat === 'Bahaya') return <span className="bg-mac-orange/20 text-mac-orange px-3 py-1 rounded-full text-xs font-bold border border-mac-orange/30">⏳ Bahaya</span>;
    return <span className="bg-mac-blue/20 text-mac-blue px-3 py-1 rounded-full text-xs font-bold border border-mac-blue/30">Aman</span>;
  };

  return (
    <div className="flex h-screen bg-mac-dark text-white overflow-hidden font-sans">
      {/* Sidebar */}
      <div className="w-64 glass border-r border-white/10 p-6 flex flex-col justify-between z-10">
        <div>
          <div className="flex items-center gap-3 mb-12">
            <img src={eldiruLogo} alt="EldiruKu Logo" className="w-10 h-10 object-contain rounded-xl shadow-lg" />
            <h1 className="text-xl font-bold tracking-tight">Eldiru<span className="text-mac-blue">Ku</span></h1>
          </div>
          
          <nav className="space-y-2">
            {[
              { id: 'Dashboard', icon: <LayoutDashboard size={20} /> },
              { id: 'Kalender', icon: <Calendar size={20} /> },
              { id: 'AI Agent', icon: <Bot size={20} /> },
              { id: 'Pengaturan', icon: <Settings size={20} /> }
            ].map(tab => (
              <button 
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`w-full flex items-center gap-3 px-4 py-3 rounded-2xl transition-all font-medium ${
                  activeTab === tab.id 
                    ? 'bg-white/10 text-white shadow-sm' 
                    : 'text-mac-text-secondary hover:bg-white/5 hover:text-white'
                }`}
              >
                {tab.icon} {tab.id}
              </button>
            ))}
          </nav>
        </div>
        
        <button onClick={handleSync} disabled={isLoading} className="flex items-center justify-center gap-2 w-full py-3 rounded-2xl bg-mac-card hover:bg-mac-card/80 border border-white/10 transition-all font-medium">
          <RefreshCw size={18} className={isLoading ? "animate-spin" : ""} />
          {isLoading ? "Sinkronisasi..." : "Sync Moodle"}
        </button>
      </div>

      {/* Main Content */}
      <div className="flex-1 overflow-y-auto relative p-8">
        
        {/* Dashboard Tab */}
        {activeTab === 'Dashboard' && (
          <div className="animate-in fade-in duration-300">
            <div className="flex justify-between items-center mb-10">
              <h2 className="text-3xl font-bold">Assignments</h2>
              <div className="flex bg-mac-card p-1 rounded-2xl border border-white/5 shadow-inner">
                {['Semua', 'Aman', 'Tenggat', 'Bahaya', 'Selesai'].map(f => (
                  <button 
                    key={f} onClick={() => setFilter(f)}
                    className={`px-5 py-2 rounded-xl text-sm font-medium transition-all ${filter === f ? 'bg-white/10 text-white shadow-sm' : 'text-mac-text-secondary hover:text-white'}`}
                  >
                    {f}
                  </button>
                ))}
              </div>
            </div>

            {isLoading && courses.length === 0 ? (
               <div className="flex h-64 items-center justify-center text-mac-text-secondary">Memuat data dari sistem...</div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 pb-20">
                {allAssignments.length === 0 && <div className="col-span-full text-center text-mac-text-secondary py-10">Tidak ada tugas dalam kategori ini.</div>}
                {allAssignments.map(assign => (
                  <div key={assign.id} className="glass rounded-[24px] p-6 flex flex-col hover:-translate-y-1 hover:shadow-2xl hover:shadow-white/5 transition-all duration-300 group">
                    <div className="flex justify-between items-start mb-4">
                      <span className="text-xs font-semibold uppercase tracking-wider text-mac-text-secondary max-w-[70%] truncate">{assign.courseName}</span>
                      {renderBadge(assign.cat)}
                    </div>
                    <h3 className="text-lg font-bold leading-tight mb-2 line-clamp-2">{assign.name}</h3>
                    <div className="flex items-center gap-2 text-sm text-mac-text-secondary mt-auto mb-6">
                      <Clock size={16} />
                      <span className="truncate">{assign.due_date || 'Tidak ada tenggat'}</span>
                    </div>
                    <button onClick={() => setSelectedAssign(assign)} className="w-full py-3 rounded-2xl bg-white/5 group-hover:bg-mac-blue text-white font-medium transition-all border border-white/10 group-hover:border-mac-blue/50 shadow-sm">
                      Lihat Detail
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Kalender Tab */}
        {activeTab === 'Kalender' && (
          <div className="animate-in fade-in duration-300 max-w-5xl mx-auto pb-20">
            <div className="flex items-center justify-between mb-8">
              <div className="flex items-center gap-4">
                <div className="w-16 h-16 rounded-2xl bg-mac-card border border-white/10 flex items-center justify-center shadow-lg">
                  <Calendar size={32} className="text-mac-blue" />
                </div>
                <div>
                  <h2 className="text-3xl font-bold">Kalender Akademik</h2>
                  <p className="text-mac-text-secondary mt-1">Pantau jadwal tugas Anda dalam tampilan kalender bulanan.</p>
                </div>
              </div>
              <button 
                onClick={() => window.pywebview?.api?.test_notification()}
                className="flex items-center gap-2 px-4 py-2 bg-mac-card hover:bg-white/10 border border-white/10 rounded-xl transition-all shadow-sm text-sm font-medium"
              >
                <Bell size={16} className="text-mac-orange" />
                Test Notif
              </button>
            </div>

            <div className="flex flex-col lg:flex-row gap-8 items-start">
              {/* Calendar Grid */}
              <div className="flex-1 glass rounded-3xl p-6 shadow-2xl w-full border border-white/10">
                <div className="flex justify-between items-center mb-6">
                  <h3 className="text-2xl font-bold capitalize">
                    {currentMonth.toLocaleString('id-ID', { month: 'long', year: 'numeric' })}
                  </h3>
                  <div className="flex gap-2">
                    <button onClick={prevMonth} className="p-2 rounded-xl bg-white/5 hover:bg-white/10 transition-colors border border-white/10">
                      <ChevronLeft size={20} />
                    </button>
                    <button onClick={nextMonth} className="p-2 rounded-xl bg-white/5 hover:bg-white/10 transition-colors border border-white/10">
                      <ChevronRight size={20} />
                    </button>
                  </div>
                </div>
                
                <div className="grid grid-cols-7 gap-2 mb-2 text-center text-mac-text-secondary font-medium text-sm">
                  {['Min', 'Sen', 'Sel', 'Rab', 'Kam', 'Jum', 'Sab'].map(d => (
                    <div key={d} className="py-2">{d}</div>
                  ))}
                </div>
                
                <div className="grid grid-cols-7 gap-2">
                  {Array.from({ length: firstDay }).map((_, i) => (
                    <div key={`empty-${i}`} className="h-16 rounded-xl bg-transparent" />
                  ))}
                  
                  {Array.from({ length: daysInMonth }).map((_, i) => {
                    const d = i + 1;
                    const dateObj = new Date(currentMonth.getFullYear(), currentMonth.getMonth(), d);
                    const dateStr = getLocalDateStr(dateObj);
                    const tasks = assignmentsByDate[dateStr] || [];
                    const isSelected = selectedDateStr === dateStr;
                    const isToday = getLocalDateStr(new Date()) === dateStr;
                    
                    return (
                      <button 
                        key={d} 
                        onClick={() => setSelectedDate(dateObj)}
                        className={`h-16 rounded-xl flex flex-col items-center justify-start py-2 relative transition-all border ${
                          isSelected ? 'bg-mac-blue/20 border-mac-blue' : 
                          isToday ? 'bg-white/10 border-white/20' : 
                          'bg-mac-card hover:bg-white/5 border-white/5'
                        }`}
                      >
                        <span className={`text-sm font-semibold ${isSelected ? 'text-mac-blue' : isToday ? 'text-white' : 'text-gray-300'}`}>
                          {d}
                        </span>
                        
                        <div className="flex gap-1 mt-1 flex-wrap justify-center px-1">
                          {tasks.map((t, idx) => {
                            if(idx > 2) return null; // Max 3 dots
                            const catColor = t.cat === 'Selesai' ? 'bg-mac-green' : 
                                             t.cat === 'Tenggat' ? 'bg-mac-red shadow-[0_0_8px_rgba(255,59,48,0.6)]' : 
                                             t.cat === 'Bahaya' ? 'bg-mac-orange' : 'bg-mac-blue';
                            return <div key={idx} className={`w-1.5 h-1.5 rounded-full ${catColor}`} />;
                          })}
                          {tasks.length > 3 && <div className="w-1.5 h-1.5 rounded-full bg-gray-400" />}
                        </div>
                      </button>
                    );
                  })}
                </div>
              </div>

              {/* Agenda Panel */}
              <div className="w-full lg:w-96 flex flex-col gap-4">
                <div className="glass rounded-3xl p-6 shadow-xl flex-1 border border-white/10 min-h-[400px]">
                  <h3 className="text-lg font-bold mb-1 capitalize">
                    {selectedDate.toLocaleString('id-ID', { weekday: 'long', day: 'numeric', month: 'long' })}
                  </h3>
                  <p className="text-mac-text-secondary text-sm mb-6">
                    {selectedAssignments.length} Tugas dijadwalkan
                  </p>
                  
                  <div className="space-y-4 max-h-[500px] overflow-y-auto pr-2">
                    {selectedAssignments.length === 0 ? (
                      <div className="text-center py-10 text-mac-text-secondary text-sm">
                        Tidak ada aktivitas hari ini. Santai dulu! ☕
                      </div>
                    ) : (
                      selectedAssignments.map((a, i) => (
                        <div key={i} onClick={() => setSelectedAssign(a)} className="bg-mac-card p-4 rounded-2xl border border-white/5 hover:bg-white/5 cursor-pointer transition-all group shadow-sm">
                          <div className="flex justify-between items-start mb-2">
                            <span className="text-xs font-bold text-mac-text-secondary truncate max-w-[60%]">{a.courseName}</span>
                            {renderBadge(a.cat)}
                          </div>
                          <h4 className="font-bold text-sm leading-tight group-hover:text-mac-blue transition-colors mb-2">{a.name}</h4>
                          <div className="text-xs text-mac-text-secondary flex items-center gap-1">
                            <Clock size={12} /> {a.due_date}
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* AI Agent Tab */}
        {activeTab === 'AI Agent' && (
          <div className="animate-in fade-in duration-300 h-full flex flex-col max-w-4xl mx-auto">
             <div className="flex items-center gap-4 mb-6">
              <div className="w-16 h-16 rounded-2xl bg-gradient-to-tr from-mac-blue to-purple-600 flex items-center justify-center shadow-lg shadow-mac-blue/20">
                <Bot size={32} className="text-white" />
              </div>
              <div>
                <h2 className="text-3xl font-bold">Gemini Academic Agent</h2>
                <p className="text-mac-text-secondary mt-1">Tanyakan apa saja seputar tugas, jadwal, atau materi kuliah.</p>
              </div>
            </div>

            <div className="flex-1 glass rounded-3xl border border-white/10 flex flex-col overflow-hidden mb-6">
              <div className="flex-1 overflow-y-auto p-6 space-y-6">
                {chatHistory.map((msg, i) => (
                  <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                    <div className={`max-w-[80%] rounded-2xl p-4 ${msg.role === 'user' ? 'bg-mac-blue text-white rounded-br-none' : 'bg-mac-card border border-white/5 text-gray-200 rounded-bl-none'} shadow-md`}>
                      <p className="whitespace-pre-wrap leading-relaxed">{msg.text}</p>
                    </div>
                  </div>
                ))}
                {isAiLoading && (
                  <div className="flex justify-start">
                    <div className="bg-mac-card border border-white/5 rounded-2xl rounded-bl-none p-4 flex gap-2 items-center shadow-md">
                      <div className="w-2 h-2 rounded-full bg-white/40 animate-bounce" />
                      <div className="w-2 h-2 rounded-full bg-white/40 animate-bounce" style={{animationDelay: '0.2s'}} />
                      <div className="w-2 h-2 rounded-full bg-white/40 animate-bounce" style={{animationDelay: '0.4s'}} />
                    </div>
                  </div>
                )}
                <div ref={chatEndRef} />
              </div>
              
              <form onSubmit={handleSendChat} className="p-4 bg-white/5 border-t border-white/10 flex gap-4">
                <input 
                  type="text" 
                  value={chatInput} 
                  onChange={e => setChatInput(e.target.value)}
                  placeholder="Ketik pesan di sini..." 
                  className="flex-1 bg-black/30 border border-white/10 rounded-xl px-5 py-4 focus:outline-none focus:border-mac-blue transition-colors"
                />
                <button type="submit" disabled={isAiLoading || !chatInput.trim()} className="w-14 bg-mac-blue hover:bg-blue-600 disabled:bg-mac-blue/50 rounded-xl flex items-center justify-center transition-colors">
                  <Send size={20} className="text-white" />
                </button>
              </form>
            </div>
          </div>
        )}

        {/* Pengaturan Tab */}
        {activeTab === 'Pengaturan' && (
          <div className="animate-in fade-in duration-300 max-w-2xl mx-auto pb-20">
            <div className="flex items-center gap-4 mb-10">
              <div className="w-16 h-16 rounded-2xl bg-mac-card border border-white/10 flex items-center justify-center shadow-lg">
                <Settings size={32} className="text-mac-text-secondary" />
              </div>
              <div>
                <h2 className="text-3xl font-bold">Sistem Pengaturan</h2>
                <p className="text-mac-text-secondary mt-1">Konfigurasi sinkronisasi Moodle dan kecerdasan buatan.</p>
              </div>
            </div>

            <form onSubmit={handleSaveSettings} className="glass rounded-3xl p-8 space-y-6 shadow-2xl">
              <div>
                <h3 className="text-lg font-bold mb-4 border-b border-white/10 pb-2">Kredensial SSO Unsoed</h3>
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-mac-text-secondary mb-1">NIM / Username</label>
                    <input type="text" value={settings.username} onChange={e => setSettings({...settings, username: e.target.value})} className="w-full bg-black/40 border border-white/10 rounded-xl px-4 py-3 focus:border-mac-blue outline-none" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-mac-text-secondary mb-1">Password</label>
                    <div className="relative">
                      <input type={showPassword ? "text" : "password"} value={settings.password} onChange={e => setSettings({...settings, password: e.target.value})} className="w-full bg-black/40 border border-white/10 rounded-xl px-4 py-3 focus:border-mac-blue outline-none" />
                      <button type="button" onClick={() => setShowPassword(!showPassword)} className="absolute right-4 top-3.5 text-white/40 hover:text-white">
                        {showPassword ? <EyeOff size={20}/> : <Eye size={20}/>}
                      </button>
                    </div>
                  </div>
                </div>
              </div>

              <div className="pt-4">
                <h3 className="text-lg font-bold mb-4 border-b border-white/10 pb-2">Gemini AI Engine</h3>
                <div>
                  <label className="block text-sm font-medium text-mac-text-secondary mb-1">Google Gemini API Key</label>
                  <input type="password" value={settings.gemini} onChange={e => setSettings({...settings, gemini: e.target.value})} placeholder="AIzaSy..." className="w-full bg-black/40 border border-white/10 rounded-xl px-4 py-3 focus:border-purple-500 outline-none" />
                  <p className="text-xs text-mac-text-secondary mt-2">Kunci API diperlukan agar fitur AI Agent dapat merespons pertanyaan Anda.</p>
                </div>
              </div>

              <div className="pt-6 flex items-center justify-between">
                <span className="text-sm text-mac-green font-medium">{saveMsg}</span>
                <button type="submit" disabled={isSaving} className="flex items-center gap-2 bg-mac-blue hover:bg-blue-600 px-6 py-3 rounded-xl font-medium transition-all">
                  <Save size={18} /> {isSaving ? 'Menyimpan...' : 'Simpan Pengaturan'}
                </button>
              </div>
            </form>
          </div>
        )}
      </div>

      {/* Modal Detail (Same as before) */}
      {selectedAssign && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
          <div className="absolute inset-0 bg-black/60 backdrop-blur-sm" onClick={() => setSelectedAssign(null)}></div>
          
          <div className="relative w-full max-w-2xl max-h-[85vh] glass rounded-[32px] overflow-hidden flex flex-col shadow-2xl shadow-black/50 animate-in fade-in zoom-in-95 duration-200">
            <div className="flex justify-between items-center p-6 border-b border-white/10">
              <div>
                <p className="text-sm text-mac-blue font-semibold">{selectedAssign.courseName}</p>
                <h2 className="text-2xl font-bold">{selectedAssign.name}</h2>
              </div>
              <button onClick={() => setSelectedAssign(null)} className="p-2 rounded-full bg-white/10 hover:bg-white/20 transition-all">
                <X size={20} />
              </button>
            </div>
            
            <div className="p-6 overflow-y-auto flex-1 space-y-6">
              <div className="bg-mac-card rounded-2xl p-5 border border-white/5">
                {selectedAssign.opened && <div className="flex justify-between mb-2"><span className="text-mac-text-secondary">Opened</span><span className="font-semibold">{selectedAssign.opened}</span></div>}
                <div className="flex justify-between"><span className="text-mac-text-secondary">Due</span><span className="font-semibold">{selectedAssign.due_date || 'Tidak ada tenggat'}</span></div>
              </div>
              
              <div className="text-sm leading-relaxed text-gray-300 whitespace-pre-wrap">
                {selectedAssign.description || 'Tidak ada deskripsi tersedia.'}
              </div>
              
              {selectedAssign.url && (
                <button 
                  onClick={() => window.pywebview?.api?.open_url(selectedAssign.url)}
                  className="w-full py-4 rounded-2xl bg-[#3E2723] hover:bg-[#4E342E] border border-orange-900/50 text-white font-bold transition-all flex items-center justify-center gap-2"
                >
                  <FileText size={18} /> Add submission
                </button>
              )}
              
              <div>
                <h3 className="text-xl font-bold mb-4">Submission status</h3>
                <div className="rounded-2xl overflow-hidden border border-white/10">
                  {Object.entries(selectedAssign.status_table || {
                    "Submission status": selectedAssign.submission_status || "Belum mengumpulkan",
                    "Grading status": "Not graded",
                    "Time remaining": "-"
                  }).map(([k, v], idx) => {
                    const isSuccess = (k === 'Submission status' && v.toLowerCase().includes('submitted')) || 
                                      (k === 'Time remaining' && (v.toLowerCase().includes('early') || v.toLowerCase().includes('submitted')));
                    return (
                      <div key={k} className={`flex border-b border-white/5 last:border-0 ${isSuccess ? 'bg-[#C8E6C9] text-[#1B5E20]' : (idx % 2 === 0 ? 'bg-mac-card/50 text-white' : 'bg-transparent text-white')} p-4`}>
                        <div className="w-1/3 font-semibold">{k}</div>
                        <div className="w-2/3">{v}</div>
                      </div>
                    )
                  })}
                </div>
              </div>

              {selectedAssign.pdf_links && (
                <div>
                  <h3 className="font-bold mb-3">Lampiran</h3>
                  <div className="space-y-2">
                    {selectedAssign.pdf_links.split('\n').filter(Boolean).map(link => {
                      const filename = decodeURIComponent(link.split('/').pop().split('?')[0]) || link;
                      return (
                        <button key={link} onClick={() => window.pywebview?.api?.open_url(link)} className="w-full flex items-center gap-3 p-4 rounded-2xl bg-mac-card hover:bg-mac-card/80 border border-white/5 transition-all text-left">
                          <FileText className="text-mac-blue" size={20} />
                          <span className="truncate flex-1">{filename}</span>
                        </button>
                      )
                    })}
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
