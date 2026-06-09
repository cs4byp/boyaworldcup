import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { Plus, Edit, Trash2, Save, X, Trophy } from 'lucide-react';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { Label } from '../../components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../../components/ui/select';
import { TeamFlag } from '../../components/TeamFlag';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const MATCH_TYPES = [
  { group: 'Fase Grup', items: ['Grup A', 'Grup B', 'Grup C', 'Grup D', 'Grup E', 'Grup F', 'Grup G', 'Grup H', 'Grup I', 'Grup J', 'Grup K', 'Grup L'] },
  { group: 'Fase Knockout', items: ['32 Besar', '16 Besar', 'Perempat Final', 'Semi Final', 'Perebutan Juara 3', 'Final'] }
];

const emptyForm = {
  match_type: 'Grup A',
  date: '',
  time: '',
  home_team: '',
  away_team: '',
  stadium: '',
  status: 'scheduled'
};

export const AdminMatches = () => {
  const [fixtures, setFixtures] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [formData, setFormData] = useState(emptyForm);
  const [scoreModal, setScoreModal] = useState(null);
  const [scoreData, setScoreData] = useState({ home_score: 0, away_score: 0 });

  useEffect(() => {
    fetchFixtures();
  }, []);

  const fetchFixtures = async () => {
    try {
      const { data } = await axios.get(`${API}/fixtures`, { withCredentials: true });
      setFixtures(data);
    } catch (error) {
      toast.error('Gagal memuat data pertandingan');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingId) {
        await axios.put(`${API}/fixtures/${editingId}`, formData, { withCredentials: true });
        toast.success('Pertandingan berhasil diupdate');
      } else {
        await axios.post(`${API}/fixtures`, formData, { withCredentials: true });
        toast.success('Pertandingan berhasil ditambahkan');
      }
      resetForm();
      fetchFixtures();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Gagal menyimpan pertandingan');
    }
  };

  const handleEdit = (fixture) => {
    setFormData({
      match_type: fixture.match_type,
      date: fixture.date,
      time: fixture.time,
      home_team: fixture.home_team,
      away_team: fixture.away_team,
      stadium: fixture.stadium || '',
      status: fixture.status
    });
    setEditingId(fixture.id);
    setShowForm(true);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleDelete = async (id) => {
    if (window.confirm('Yakin ingin menghapus pertandingan ini? Klasemen grup juga akan diperbarui.')) {
      try {
        await axios.delete(`${API}/fixtures/${id}`, { withCredentials: true });
        toast.success('Pertandingan berhasil dihapus');
        fetchFixtures();
      } catch (error) {
        toast.error('Gagal menghapus pertandingan');
      }
    }
  };

  const openScoreModal = (fixture) => {
    setScoreModal(fixture);
    setScoreData({
      home_score: fixture.home_score ?? 0,
      away_score: fixture.away_score ?? 0
    });
  };

  const handleScoreSubmit = async () => {
    try {
      await axios.post(`${API}/results`, {
        fixture_id: scoreModal.id,
        home_score: parseInt(scoreData.home_score),
        away_score: parseInt(scoreData.away_score)
      }, { withCredentials: true });
      toast.success('Hasil disimpan. Pertandingan pindah ke Results, klasemen/knockout terupdate otomatis.');
      setScoreModal(null);
      fetchFixtures();
    } catch (error) {
      toast.error('Gagal menyimpan hasil');
    }
  };

  const handleResetScore = async () => {
    if (!window.confirm('Yakin batalkan skor ini? Pertandingan kembali ke status "Belum Dimulai" dan klasemen grup akan diperbarui.')) return;
    try {
      await axios.post(`${API}/results/${scoreModal.id}/reset`, {}, { withCredentials: true });
      toast.success('Skor dibatalkan. Pertandingan kembali ke status Belum Dimulai.');
      setScoreModal(null);
      fetchFixtures();
    } catch (error) {
      toast.error('Gagal membatalkan skor');
    }
  };

  const resetForm = () => {
    setFormData(emptyForm);
    setEditingId(null);
    setShowForm(false);
  };

  return (
    <div className="p-4 sm:p-8">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between mb-6 sm:mb-8 gap-3">
        <h1 className="text-3xl sm:text-4xl font-[900] uppercase tracking-tighter text-white font-['Barlow_Condensed']">
          Kelola Pertandingan
        </h1>
        <Button
          data-testid="add-match-button"
          onClick={() => setShowForm(!showForm)}
          className="bg-[#39FF14] text-black font-bold uppercase tracking-tight rounded-sm px-6 py-3 hover:bg-[#32E612] transition-colors flex items-center space-x-2"
        >
          {showForm ? <X className="w-5 h-5" /> : <Plus className="w-5 h-5" />}
          <span>{showForm ? 'Tutup' : 'Tambah Pertandingan'}</span>
        </Button>
      </div>

      {showForm && (
        <div className="bg-[#12121A] border border-white/10 rounded-sm p-6 mb-8">
          <h2 className="text-2xl font-bold uppercase text-white font-['Barlow_Condensed'] mb-6">
            {editingId ? 'Edit Pertandingan' : 'Tambah Pertandingan Baru'}
          </h2>
          <form onSubmit={handleSubmit} className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="md:col-span-2">
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2 block">Jenis Pertandingan</Label>
              <Select value={formData.match_type} onValueChange={(value) => setFormData({...formData, match_type: value})}>
                <SelectTrigger data-testid="match-type-select" className="bg-black border-white/20 text-white">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {MATCH_TYPES.map((grp) => (
                    <React.Fragment key={grp.group}>
                      <div className="px-2 py-1.5 text-[10px] uppercase tracking-wider text-[#A0A0AB] font-bold">{grp.group}</div>
                      {grp.items.map((item) => (
                        <SelectItem key={item} value={item}>{item}</SelectItem>
                      ))}
                    </React.Fragment>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div>
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2 block">Tim Home</Label>
              <Input
                data-testid="match-home-team-input"
                value={formData.home_team}
                onChange={(e) => setFormData({...formData, home_team: e.target.value})}
                className="bg-black border-white/20 text-white"
                placeholder="Indonesia, Brazil, dll"
                required
              />
            </div>

            <div>
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2 block">Tim Away</Label>
              <Input
                data-testid="match-away-team-input"
                value={formData.away_team}
                onChange={(e) => setFormData({...formData, away_team: e.target.value})}
                className="bg-black border-white/20 text-white"
                placeholder="Argentina, Prancis, dll"
                required
              />
            </div>

            <div>
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2 block">Tanggal</Label>
              <Input
                data-testid="match-date-input"
                type="date"
                value={formData.date}
                onChange={(e) => setFormData({...formData, date: e.target.value})}
                className="bg-black border-white/20 text-white"
                required
              />
            </div>

            <div>
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2 block">Jam</Label>
              <Input
                data-testid="match-time-input"
                type="time"
                value={formData.time}
                onChange={(e) => setFormData({...formData, time: e.target.value})}
                className="bg-black border-white/20 text-white"
                required
              />
            </div>

            <div className="md:col-span-2">
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2 block">Stadion (Opsional)</Label>
              <Input
                data-testid="match-stadium-input"
                value={formData.stadium}
                onChange={(e) => setFormData({...formData, stadium: e.target.value})}
                className="bg-black border-white/20 text-white"
                placeholder="Nama Stadion"
              />
            </div>

            <div className="md:col-span-2 flex space-x-4">
              <Button
                type="submit"
                data-testid="match-submit-button"
                className="bg-[#39FF14] text-black font-bold uppercase tracking-tight rounded-sm px-6 py-3 hover:bg-[#32E612] transition-colors flex items-center space-x-2"
              >
                <Save className="w-5 h-5" />
                <span>Simpan</span>
              </Button>
              <Button
                type="button"
                onClick={resetForm}
                className="bg-transparent border border-white/20 text-white font-bold uppercase tracking-tight rounded-sm px-6 py-3 hover:bg-white/10 transition-colors"
              >
                Batal
              </Button>
            </div>
          </form>
        </div>
      )}

      <div className="bg-[#12121A] border border-white/10 rounded-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-white/20 bg-[#1C1C26]">
                <th className="text-xs uppercase tracking-wider text-[#A0A0AB] py-3 px-4 font-bold">Jenis</th>
                <th className="text-xs uppercase tracking-wider text-[#A0A0AB] py-3 px-4 font-bold">Pertandingan</th>
                <th className="text-xs uppercase tracking-wider text-[#A0A0AB] py-3 px-4 font-bold">Jadwal</th>
                <th className="text-xs uppercase tracking-wider text-[#A0A0AB] py-3 px-4 font-bold">Status</th>
                <th className="text-xs uppercase tracking-wider text-[#A0A0AB] py-3 px-4 font-bold text-right">Aksi</th>
              </tr>
            </thead>
            <tbody>
              {fixtures.length === 0 ? (
                <tr>
                  <td colSpan="5" className="text-center py-12 text-[#A0A0AB]">Belum ada pertandingan. Klik "Tambah Pertandingan" untuk memulai.</td>
                </tr>
              ) : fixtures.map((fixture) => (
                <tr key={fixture.id} data-testid={`match-row-${fixture.id}`} className="border-b border-white/10 hover:bg-white/5">
                  <td className="py-3 px-4">
                    <span className="text-xs uppercase tracking-wider text-[#39FF14] font-bold bg-[#39FF14]/10 px-2 py-1 rounded-sm">
                      {fixture.match_type}
                    </span>
                  </td>
                  <td className="py-3 px-4">
                    <div className="text-white font-bold flex items-center space-x-2 flex-wrap">
                      <TeamFlag team={fixture.home_team} size="sm" />
                      <span className="text-[#A0A0AB] mx-1">vs</span>
                      <TeamFlag team={fixture.away_team} size="sm" />
                    </div>
                    {fixture.home_score !== null && fixture.home_score !== undefined && (
                      <div className="text-sm text-[#39FF14] font-bold mt-1">
                        Skor: {fixture.home_score} - {fixture.away_score}
                      </div>
                    )}
                  </td>
                  <td className="py-3 px-4 text-[#A0A0AB]">
                    <div>{new Date(fixture.date).toLocaleDateString('id-ID', { day: 'numeric', month: 'short', year: 'numeric' })}</div>
                    <div className="text-xs">{fixture.time} WIB</div>
                  </td>
                  <td className="py-3 px-4">
                    <span className={`text-[10px] font-bold px-2 py-1 rounded-sm uppercase tracking-wider ${
                      fixture.status === 'finished' ? 'bg-white/10 text-[#A0A0AB]' : 'bg-[#39FF14] text-black'
                    }`}>
                      {fixture.status === 'finished' ? 'Selesai' : 'Jadwal'}
                    </span>
                  </td>
                  <td className="py-3 px-4">
                    <div className="flex space-x-2 justify-end">
                      <Button
                        data-testid={`match-score-${fixture.id}`}
                        size="sm"
                        onClick={() => openScoreModal(fixture)}
                        className="bg-[#39FF14]/20 text-[#39FF14] hover:bg-[#39FF14]/30 text-xs font-bold uppercase"
                      >
                        <Trophy className="w-4 h-4 mr-1" />
                        {fixture.status === 'finished' ? 'Edit Skor' : 'Input Skor'}
                      </Button>
                      <Button
                        data-testid={`match-edit-${fixture.id}`}
                        size="sm"
                        onClick={() => handleEdit(fixture)}
                        className="bg-white/10 text-white hover:bg-white/20"
                      >
                        <Edit className="w-4 h-4" />
                      </Button>
                      <Button
                        data-testid={`match-delete-${fixture.id}`}
                        size="sm"
                        onClick={() => handleDelete(fixture.id)}
                        className="bg-[#FF3B30]/20 text-[#FF3B30] hover:bg-[#FF3B30]/30"
                      >
                        <Trash2 className="w-4 h-4" />
                      </Button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {scoreModal && (
        <div className="fixed inset-0 bg-black/80 flex items-center justify-center z-50 p-4" onClick={() => setScoreModal(null)}>
          <div className="bg-[#12121A] border border-white/10 rounded-sm p-6 max-w-md w-full" onClick={(e) => e.stopPropagation()}>
            <h3 className="text-xl font-bold uppercase text-white font-['Barlow_Condensed'] mb-2">
              {scoreModal.status === 'finished' ? 'Edit Skor' : 'Input Skor'}
            </h3>
            <p className="text-xs text-[#39FF14] mb-1">{scoreModal.match_type}</p>
            <p className="text-sm text-[#A0A0AB] mb-6">{scoreModal.home_team} vs {scoreModal.away_team}</p>

            <div className="grid grid-cols-2 gap-4 mb-6">
              <div>
                <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2 block">{scoreModal.home_team}</Label>
                <Input
                  data-testid="score-home-input"
                  type="number"
                  min="0"
                  value={scoreData.home_score}
                  onChange={(e) => setScoreData({...scoreData, home_score: e.target.value})}
                  className="bg-black border-white/20 text-white text-2xl text-center font-bold"
                />
              </div>
              <div>
                <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2 block">{scoreModal.away_team}</Label>
                <Input
                  data-testid="score-away-input"
                  type="number"
                  min="0"
                  value={scoreData.away_score}
                  onChange={(e) => setScoreData({...scoreData, away_score: e.target.value})}
                  className="bg-black border-white/20 text-white text-2xl text-center font-bold"
                />
              </div>
            </div>

            <div className="flex flex-col space-y-3">
              <div className="flex space-x-3">
                <Button
                  data-testid="score-submit-button"
                  onClick={handleScoreSubmit}
                  className="flex-1 bg-[#39FF14] text-black font-bold uppercase tracking-tight rounded-sm py-3 hover:bg-[#32E612]"
                >
                  {scoreModal.status === 'finished' ? 'Simpan Perubahan' : 'Simpan Skor'}
                </Button>
                <Button
                  onClick={() => setScoreModal(null)}
                  className="bg-transparent border border-white/20 text-white font-bold uppercase tracking-tight rounded-sm px-6 py-3 hover:bg-white/10"
                >
                  Batal
                </Button>
              </div>
              {scoreModal.status === 'finished' && (
                <Button
                  data-testid="score-reset-button"
                  onClick={handleResetScore}
                  className="w-full bg-[#FF3B30]/15 border border-[#FF3B30]/40 text-[#FF3B30] font-bold uppercase tracking-tight rounded-sm py-3 hover:bg-[#FF3B30]/25"
                >
                  Batalkan Skor (Kembali ke Belum Dimulai)
                </Button>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
