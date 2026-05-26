import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { BarChart3, Calendar, Award, Target } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export const AdminDashboard = () => {
  const [stats, setStats] = useState({
    fixtures: 0,
    results: 0,
    standings: 0,
    knockout: 0
  });

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const [fixtures, results, standings, knockout] = await Promise.all([
        axios.get(`${API}/fixtures`, { withCredentials: true }),
        axios.get(`${API}/results`, { withCredentials: true }),
        axios.get(`${API}/standings`, { withCredentials: true }),
        axios.get(`${API}/knockout`, { withCredentials: true })
      ]);
      setStats({
        fixtures: fixtures.data.length,
        results: results.data.length,
        standings: standings.data.length,
        knockout: knockout.data.length
      });
    } catch (error) {
      console.error('Error fetching stats:', error);
    }
  };

  const statCards = [
    { label: 'Total Fixtures', value: stats.fixtures, icon: Calendar, color: 'text-[#39FF14]' },
    { label: 'Completed Matches', value: stats.results, icon: BarChart3, color: 'text-[#39FF14]' },
    { label: 'Team Standings', value: stats.standings, icon: Award, color: 'text-[#39FF14]' },
    { label: 'Knockout Matches', value: stats.knockout, icon: Target, color: 'text-[#39FF14]' }
  ];

  return (
    <div className="p-8">
      <h1 className="text-4xl font-[900] uppercase tracking-tighter text-white font-['Barlow_Condensed'] mb-8">
        Dashboard
      </h1>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {statCards.map((stat) => {
          const Icon = stat.icon;
          return (
            <div
              key={stat.label}
              data-testid={`stat-card-${stat.label.toLowerCase().replace(/\s+/g, '-')}`}
              className="bg-[#12121A] border border-white/10 rounded-sm p-6 hover:border-white/20 transition-all duration-200"
            >
              <div className="flex items-center justify-between mb-4">
                <Icon className={`w-8 h-8 ${stat.color}`} />
              </div>
              <div className="text-4xl font-[900] text-white mb-2">{stat.value}</div>
              <div className="text-sm uppercase tracking-wider text-[#A0A0AB] font-bold">{stat.label}</div>
            </div>
          );
        })}
      </div>

      <div className="mt-12 bg-[#12121A] border border-white/10 rounded-sm p-8">
        <h2 className="text-2xl font-bold uppercase tracking-tight text-white font-['Barlow_Condensed'] mb-4">
          Selamat Datang di POKERBOYA Admin Panel
        </h2>
        <p className="text-[#A0A0AB] mb-4">
          Gunakan menu di sebelah kiri untuk mengelola data Piala Dunia 2026:
        </p>
        <ul className="list-disc list-inside space-y-2 text-[#A0A0AB]">
          <li><span className="font-bold text-white">Matches</span> - Tambah, edit, atau hapus jadwal pertandingan</li>
          <li><span className="font-bold text-white">Standings</span> - Kelola klasemen grup</li>
          <li><span className="font-bold text-white">Knockout</span> - Atur pertandingan fase gugur</li>
        </ul>
      </div>
    </div>
  );
};