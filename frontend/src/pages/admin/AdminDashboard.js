import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { BarChart3, Calendar, Award, Target, Database, Loader2, Zap, ChevronRight } from 'lucide-react';
import { Button } from '../../components/ui/button';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export const AdminDashboard = () => {
  const [stats, setStats] = useState({
    scheduled: 0,
    finished: 0,
    standings: 0,
    knockout: 0
  });
  const [seeding, setSeeding] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [generatingNext, setGeneratingNext] = useState(false);

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const [fixtures, standings, knockout] = await Promise.all([
        axios.get(`${API}/fixtures`, { withCredentials: true }),
        axios.get(`${API}/standings`, { withCredentials: true }),
        axios.get(`${API}/knockout`, { withCredentials: true })
      ]);
      setStats({
        scheduled: fixtures.data.filter(f => f.status === 'scheduled').length,
        finished: fixtures.data.filter(f => f.status === 'finished').length,
        standings: standings.data.length,
        knockout: knockout.data.length
      });
    } catch (error) {
      console.error('Error fetching stats:', error);
    }
  };

  const handleSeed = async () => {
    if (!window.confirm('Ini akan menghapus SEMUA data fixtures & standings yang ada, lalu mengisi dengan 72 pertandingan grup FIFA World Cup 2026 (12 grup × 48 tim). Lanjutkan?')) {
      return;
    }
    setSeeding(true);
    try {
      const { data } = await axios.post(`${API}/admin/seed-worldcup`, {}, { withCredentials: true });
      toast.success(`Berhasil! ${data.fixtures_created} pertandingan, ${data.teams} tim di ${data.groups} grup.`);
      fetchStats();
    } catch (error) {
      toast.error('Gagal seed data: ' + (error.response?.data?.detail || error.message));
    } finally {
      setSeeding(false);
    }
  };

  const handleGenerateKnockout = async () => {
    if (!window.confirm('Generate Round of 32 dari top 2 setiap grup + 8 peringkat 3 terbaik. Pastikan semua fase grup sudah selesai. Lanjutkan?')) {
      return;
    }
    setGenerating(true);
    try {
      const { data } = await axios.post(`${API}/admin/generate-knockout`, {}, { withCredentials: true });
      toast.success(`Berhasil! ${data.matches_created} pertandingan Round of 32 dibuat.`);
      fetchStats();
    } catch (error) {
      toast.error(error.response?.data?.detail || error.message);
    } finally {
      setGenerating(false);
    }
  };

  const handleGenerateNextRound = async () => {
    if (!window.confirm('Generate round knockout berikutnya (16 Besar → QF → SF → Final) dari pemenang round sebelumnya?')) {
      return;
    }
    setGeneratingNext(true);
    try {
      const { data } = await axios.post(`${API}/admin/generate-next-round`, {}, { withCredentials: true });
      toast.success(`${data.message}. ${data.matches_created} match dibuat.`);
      fetchStats();
    } catch (error) {
      toast.error(error.response?.data?.detail || error.message);
    } finally {
      setGeneratingNext(false);
    }
  };

  const statCards = [
    { label: 'Jadwal Akan Datang', value: stats.scheduled, icon: Calendar },
    { label: 'Pertandingan Selesai', value: stats.finished, icon: BarChart3 },
    { label: 'Tim di Klasemen', value: stats.standings, icon: Award },
    { label: 'Match Knockout', value: stats.knockout, icon: Target }
  ];

  return (
    <div className="p-4 sm:p-8">
      <h1 className="text-3xl sm:text-4xl font-[900] uppercase tracking-tighter text-white font-['Barlow_Condensed'] mb-2">
        Dashboard
      </h1>
      <p className="text-sm sm:text-base text-[#A0A0AB] mb-6 sm:mb-8">Selamat datang di Admin Panel PokerBOYA World Cup 2026</p>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-6">
        {statCards.map((stat) => {
          const Icon = stat.icon;
          return (
            <div
              key={stat.label}
              data-testid={`stat-card-${stat.label.toLowerCase().replace(/\s+/g, '-')}`}
              className="bg-[#12121A] border border-white/10 rounded-sm p-4 sm:p-6 hover:border-[#39FF14]/30 transition-all duration-200"
            >
              <div className="flex items-center justify-between mb-2 sm:mb-4">
                <Icon className="w-6 h-6 sm:w-8 sm:h-8 text-[#39FF14]" />
              </div>
              <div className="text-3xl sm:text-4xl font-[900] text-white mb-1 sm:mb-2">{stat.value}</div>
              <div className="text-[10px] sm:text-sm uppercase tracking-wider text-[#A0A0AB] font-bold">{stat.label}</div>
            </div>
          );
        })}
      </div>

      <div className="mt-8 sm:mt-12 grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
        <div className="bg-gradient-to-br from-[#12121A] to-[#1C1C26] border border-[#39FF14]/30 rounded-sm p-6">
          <div className="flex items-start space-x-4">
            <div className="bg-[#39FF14]/10 p-3 rounded-sm flex-shrink-0">
              <Database className="w-6 h-6 text-[#39FF14]" />
            </div>
            <div className="flex-1">
              <h2 className="text-lg sm:text-xl font-bold uppercase tracking-tight text-white font-['Barlow_Condensed'] mb-2">
                Seed Data WC 2026
              </h2>
              <p className="text-xs sm:text-sm text-[#A0A0AB] mb-4">
                Isi data resmi: 48 tim, 12 grup, 72 fixtures fase grup.
              </p>
              <Button
                data-testid="seed-button"
                onClick={handleSeed}
                disabled={seeding}
                className="bg-[#39FF14] text-black font-bold uppercase tracking-tight rounded-sm px-4 py-2 hover:bg-[#32E612] transition-colors flex items-center space-x-2 disabled:opacity-50 text-sm"
              >
                {seeding ? <Loader2 className="w-4 h-4 animate-spin" /> : <Database className="w-4 h-4" />}
                <span>{seeding ? 'Memproses...' : 'Seed Data'}</span>
              </Button>
            </div>
          </div>
        </div>

        <div className="bg-gradient-to-br from-[#12121A] to-[#1C1C26] border border-[#39FF14]/30 rounded-sm p-6">
          <div className="flex items-start space-x-4">
            <div className="bg-[#39FF14]/10 p-3 rounded-sm flex-shrink-0">
              <Zap className="w-6 h-6 text-[#39FF14]" />
            </div>
            <div className="flex-1">
              <h2 className="text-lg sm:text-xl font-bold uppercase tracking-tight text-white font-['Barlow_Condensed'] mb-2">
                Generate R32
              </h2>
              <p className="text-xs sm:text-sm text-[#A0A0AB] mb-4">
                Setelah fase grup selesai: buat Round of 32 dari top 2 + 8 peringkat 3 terbaik.
              </p>
              <Button
                data-testid="generate-knockout-button"
                onClick={handleGenerateKnockout}
                disabled={generating}
                className="bg-transparent border-2 border-[#39FF14] text-[#39FF14] font-bold uppercase tracking-tight rounded-sm px-4 py-2 hover:bg-[#39FF14] hover:text-black transition-colors flex items-center space-x-2 disabled:opacity-50 text-sm"
              >
                {generating ? <Loader2 className="w-4 h-4 animate-spin" /> : <Zap className="w-4 h-4" />}
                <span>{generating ? 'Memproses...' : 'Generate R32'}</span>
              </Button>
            </div>
          </div>
        </div>

        <div className="bg-gradient-to-br from-[#12121A] to-[#1C1C26] border border-[#39FF14]/30 rounded-sm p-6">
          <div className="flex items-start space-x-4">
            <div className="bg-[#39FF14]/10 p-3 rounded-sm flex-shrink-0">
              <ChevronRight className="w-6 h-6 text-[#39FF14]" />
            </div>
            <div className="flex-1">
              <h2 className="text-lg sm:text-xl font-bold uppercase tracking-tight text-white font-['Barlow_Condensed'] mb-2">
                Next Round
              </h2>
              <p className="text-xs sm:text-sm text-[#A0A0AB] mb-4">
                Buat round berikutnya (16 Besar → QF → SF → Final) dari pemenang round sebelumnya.
              </p>
              <Button
                data-testid="generate-next-round-button"
                onClick={handleGenerateNextRound}
                disabled={generatingNext}
                className="bg-transparent border-2 border-[#39FF14] text-[#39FF14] font-bold uppercase tracking-tight rounded-sm px-4 py-2 hover:bg-[#39FF14] hover:text-black transition-colors flex items-center space-x-2 disabled:opacity-50 text-sm"
              >
                {generatingNext ? <Loader2 className="w-4 h-4 animate-spin" /> : <ChevronRight className="w-4 h-4" />}
                <span>{generatingNext ? 'Memproses...' : 'Next Round'}</span>
              </Button>
            </div>
          </div>
        </div>
      </div>

      <div className="mt-6 sm:mt-8 bg-[#12121A] border border-white/10 rounded-sm p-6 sm:p-8">
        <h2 className="text-xl sm:text-2xl font-bold uppercase tracking-tight text-white font-['Barlow_Condensed'] mb-4">
          Cara Kerja
        </h2>
        <ul className="space-y-3 text-sm sm:text-base text-[#A0A0AB]">
          <li className="flex space-x-3">
            <span className="text-[#39FF14] font-bold flex-shrink-0">1.</span>
            <span>Klik <span className="font-bold text-white">Seed Data</span> untuk isi otomatis 72 pertandingan grup FIFA WC 2026 (12 grup A-L × 48 tim)</span>
          </li>
          <li className="flex space-x-3">
            <span className="text-[#39FF14] font-bold flex-shrink-0">2.</span>
            <span>Klik <span className="font-bold text-white">Pertandingan</span> untuk tambah/edit/hapus jadwal. Jenis: <span className="font-bold text-white">Grup A-L</span> atau <span className="font-bold text-white">32 Besar, 16 Besar, Perempat/Semi/Final</span></span>
          </li>
          <li className="flex space-x-3">
            <span className="text-[#39FF14] font-bold flex-shrink-0">3.</span>
            <span>Klik <span className="font-bold text-white">Input Skor</span> untuk hasil pertandingan</span>
          </li>
          <li className="flex space-x-3">
            <span className="text-[#39FF14] font-bold flex-shrink-0">4.</span>
            <span>Setelah skor diisi: pindah ke <span className="font-bold text-white">Results</span>, klasemen ter-update otomatis, dan match knockout auto-muncul di bracket</span>
          </li>
          <li className="flex space-x-3">
            <span className="text-[#39FF14] font-bold flex-shrink-0">5.</span>
            <span>Setelah semua fase grup selesai, klik <span className="font-bold text-white">Generate R32</span> untuk buat otomatis Round of 32 dari top 2 setiap grup + 8 peringkat 3 terbaik</span>
          </li>
          <li className="flex space-x-3">
            <span className="text-[#39FF14] font-bold flex-shrink-0">6.</span>
            <span>Klik <span className="font-bold text-white">Next Round</span> untuk lanjut progression: R32 → 16 Besar → Perempat Final → Semi Final → Final (Perebutan Juara 3 otomatis dibuat dari yang kalah SF)</span>
          </li>
        </ul>
      </div>
    </div>
  );
};
