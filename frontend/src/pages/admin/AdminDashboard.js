import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { BarChart3, Calendar, Award, Target } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export const AdminDashboard = () => {
  const [stats, setStats] = useState({
    scheduled: 0,
    finished: 0,
    standings: 0,
    knockout: 0
  });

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

  const statCards = [
    { label: 'Jadwal Akan Datang', value: stats.scheduled, icon: Calendar },
    { label: 'Pertandingan Selesai', value: stats.finished, icon: BarChart3 },
    { label: 'Tim di Klasemen', value: stats.standings, icon: Award },
    { label: 'Match Knockout', value: stats.knockout, icon: Target }
  ];

  return (
    <div className="p-8">
      <h1 className="text-4xl font-[900] uppercase tracking-tighter text-white font-['Barlow_Condensed'] mb-2">
        Dashboard
      </h1>
      <p className="text-[#A0A0AB] mb-8">Selamat datang di Admin Panel PokerBOYA World Cup 2026</p>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {statCards.map((stat) => {
          const Icon = stat.icon;
          return (
            <div
              key={stat.label}
              data-testid={`stat-card-${stat.label.toLowerCase().replace(/\s+/g, '-')}`}
              className="bg-[#12121A] border border-white/10 rounded-sm p-6 hover:border-[#39FF14]/30 transition-all duration-200"
            >
              <div className="flex items-center justify-between mb-4">
                <Icon className="w-8 h-8 text-[#39FF14]" />
              </div>
              <div className="text-4xl font-[900] text-white mb-2">{stat.value}</div>
              <div className="text-sm uppercase tracking-wider text-[#A0A0AB] font-bold">{stat.label}</div>
            </div>
          );
        })}
      </div>

      <div className="mt-12 bg-[#12121A] border border-white/10 rounded-sm p-8">
        <h2 className="text-2xl font-bold uppercase tracking-tight text-white font-['Barlow_Condensed'] mb-4">
          Cara Kerja
        </h2>
        <ul className="space-y-3 text-[#A0A0AB]">
          <li className="flex space-x-3">
            <span className="text-[#39FF14] font-bold">1.</span>
            <span>Klik <span className="font-bold text-white">Pertandingan</span> di sidebar untuk menambah, edit, atau hapus jadwal pertandingan</span>
          </li>
          <li className="flex space-x-3">
            <span className="text-[#39FF14] font-bold">2.</span>
            <span>Pilih jenis pertandingan: <span className="font-bold text-white">Grup A-H</span> untuk fase grup, atau <span className="font-bold text-white">16 Besar, Perempat Final, Semi Final, Final</span> untuk knockout</span>
          </li>
          <li className="flex space-x-3">
            <span className="text-[#39FF14] font-bold">3.</span>
            <span>Klik <span className="font-bold text-white">Input Skor</span> untuk mengisi hasil pertandingan</span>
          </li>
          <li className="flex space-x-3">
            <span className="text-[#39FF14] font-bold">4.</span>
            <span>Setelah skor diisi: pertandingan pindah ke <span className="font-bold text-white">Results</span>, hilang dari Fixtures, klasemen grup ter-update otomatis, dan bracket knockout ter-update juga</span>
          </li>
        </ul>
      </div>
    </div>
  );
};
