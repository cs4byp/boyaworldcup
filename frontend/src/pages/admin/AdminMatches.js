import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { Plus, Edit, Trash2, Save, X } from 'lucide-react';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { Label } from '../../components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../../components/ui/select';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export const AdminMatches = () => {
  const [fixtures, setFixtures] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [formData, setFormData] = useState({
    stage: 'Group Stage',
    date: '',
    time: '',
    home_team: '',
    away_team: '',
    group: '',
    stadium: '',
    status: 'scheduled'
  });

  useEffect(() => {
    fetchFixtures();
  }, []);

  const fetchFixtures = async () => {
    try {
      const { data } = await axios.get(`${API}/fixtures`, { withCredentials: true });
      setFixtures(data);
    } catch (error) {
      toast.error('Gagal memuat data fixtures');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingId) {
        await axios.put(`${API}/fixtures/${editingId}`, formData, { withCredentials: true });
        toast.success('Fixture berhasil diupdate');
      } else {
        await axios.post(`${API}/fixtures`, formData, { withCredentials: true });
        toast.success('Fixture berhasil ditambahkan');
      }
      resetForm();
      fetchFixtures();
    } catch (error) {
      toast.error('Gagal menyimpan fixture');
    }
  };

  const handleEdit = (fixture) => {
    setFormData(fixture);
    setEditingId(fixture.id);
    setShowForm(true);
  };

  const handleDelete = async (id) => {
    if (window.confirm('Yakin ingin menghapus fixture ini?')) {
      try {
        await axios.delete(`${API}/fixtures/${id}`, { withCredentials: true });
        toast.success('Fixture berhasil dihapus');
        fetchFixtures();
      } catch (error) {
        toast.error('Gagal menghapus fixture');
      }
    }
  };

  const handleResultSubmit = async (fixtureId) => {
    const homeScore = prompt('Masukkan skor home team:');
    const awayScore = prompt('Masukkan skor away team:');
    if (homeScore !== null && awayScore !== null) {
      try {
        await axios.post(`${API}/results`, {
          fixture_id: fixtureId,
          home_score: parseInt(homeScore),
          away_score: parseInt(awayScore)
        }, { withCredentials: true });
        toast.success('Hasil pertandingan berhasil disimpan');
        fetchFixtures();
      } catch (error) {
        toast.error('Gagal menyimpan hasil pertandingan');
      }
    }
  };

  const resetForm = () => {
    setFormData({
      stage: 'Group Stage',
      date: '',
      time: '',
      home_team: '',
      away_team: '',
      group: '',
      stadium: '',
      status: 'scheduled'
    });
    setEditingId(null);
    setShowForm(false);
  };

  return (
    <div className="p-8">
      <div className="flex items-center justify-between mb-8">
        <h1 className="text-4xl font-[900] uppercase tracking-tighter text-white font-['Barlow_Condensed']">
          Kelola Matches
        </h1>
        <Button
          data-testid="add-match-button"
          onClick={() => setShowForm(!showForm)}
          className="bg-[#39FF14] text-black font-bold uppercase tracking-tight rounded-sm px-6 py-3 hover:bg-[#32E612] transition-colors focus:ring-2 focus:ring-white/50 flex items-center space-x-2"
        >
          {showForm ? <X className="w-5 h-5" /> : <Plus className="w-5 h-5" />}
          <span>{showForm ? 'Tutup' : 'Tambah Match'}</span>
        </Button>
      </div>

      {showForm && (
        <div className="bg-[#12121A] border border-white/10 rounded-sm p-6 mb-8">
          <h2 className="text-2xl font-bold uppercase text-white font-['Barlow_Condensed'] mb-6">
            {editingId ? 'Edit Fixture' : 'Tambah Fixture Baru'}
          </h2>
          <form onSubmit={handleSubmit} className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2">Stage</Label>
              <Select value={formData.stage} onValueChange={(value) => setFormData({...formData, stage: value})}>
                <SelectTrigger data-testid="match-stage-select" className="bg-black border-white/20 text-white">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="Group Stage">Group Stage</SelectItem>
                  <SelectItem value="Round of 16">Round of 16</SelectItem>
                  <SelectItem value="Quarter Final">Quarter Final</SelectItem>
                  <SelectItem value="Semi Final">Semi Final</SelectItem>
                  <SelectItem value="3rd Place">3rd Place</SelectItem>
                  <SelectItem value="Final">Final</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div>
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2">Date</Label>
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
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2">Time</Label>
              <Input
                data-testid="match-time-input"
                type="time"
                value={formData.time}
                onChange={(e) => setFormData({...formData, time: e.target.value})}
                className="bg-black border-white/20 text-white"
                required
              />
            </div>

            <div>
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2">Group (Optional)</Label>
              <Input
                data-testid="match-group-input"
                value={formData.group}
                onChange={(e) => setFormData({...formData, group: e.target.value})}
                className="bg-black border-white/20 text-white"
                placeholder="A, B, C, etc"
              />
            </div>

            <div>
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2">Home Team</Label>
              <Input
                data-testid="match-home-team-input"
                value={formData.home_team}
                onChange={(e) => setFormData({...formData, home_team: e.target.value})}
                className="bg-black border-white/20 text-white"
                placeholder="BRA, ARG, etc"
                required
              />
            </div>

            <div>
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2">Away Team</Label>
              <Input
                data-testid="match-away-team-input"
                value={formData.away_team}
                onChange={(e) => setFormData({...formData, away_team: e.target.value})}
                className="bg-black border-white/20 text-white"
                placeholder="FRA, GER, etc"
                required
              />
            </div>

            <div className="md:col-span-2">
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2">Stadium (Optional)</Label>
              <Input
                data-testid="match-stadium-input"
                value={formData.stadium}
                onChange={(e) => setFormData({...formData, stadium: e.target.value})}
                className="bg-black border-white/20 text-white"
                placeholder="Stadium Name"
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
              <tr className="border-b border-white/20">
                <th className="text-xs uppercase tracking-wider text-[#A0A0AB] py-3 px-4 font-bold">Date</th>
                <th className="text-xs uppercase tracking-wider text-[#A0A0AB] py-3 px-4 font-bold">Time</th>
                <th className="text-xs uppercase tracking-wider text-[#A0A0AB] py-3 px-4 font-bold">Match</th>
                <th className="text-xs uppercase tracking-wider text-[#A0A0AB] py-3 px-4 font-bold">Stage</th>
                <th className="text-xs uppercase tracking-wider text-[#A0A0AB] py-3 px-4 font-bold">Status</th>
                <th className="text-xs uppercase tracking-wider text-[#A0A0AB] py-3 px-4 font-bold">Actions</th>
              </tr>
            </thead>
            <tbody>
              {fixtures.map((fixture) => (
                <tr key={fixture.id} data-testid={`match-row-${fixture.id}`} className="border-b border-white/10 hover:bg-white/5">
                  <td className="py-3 px-4 text-[#A0A0AB]">{fixture.date}</td>
                  <td className="py-3 px-4 text-[#39FF14] font-bold">{fixture.time}</td>
                  <td className="py-3 px-4">
                    <div className="text-white font-bold">
                      {fixture.home_team} vs {fixture.away_team}
                    </div>
                    {fixture.home_score !== null && (
                      <div className="text-sm text-[#39FF14]">
                        Score: {fixture.home_score} - {fixture.away_score}
                      </div>
                    )}
                  </td>
                  <td className="py-3 px-4 text-[#A0A0AB]">{fixture.stage}</td>
                  <td className="py-3 px-4">
                    <span className={`text-[10px] font-bold px-2 py-1 rounded-sm uppercase tracking-wider ${
                      fixture.status === 'finished' ? 'bg-white/10 text-[#A0A0AB]' : 'bg-[#FF3B30] text-white'
                    }`}>
                      {fixture.status}
                    </span>
                  </td>
                  <td className="py-3 px-4">
                    <div className="flex space-x-2">
                      {fixture.status === 'scheduled' && (
                        <Button
                          data-testid={`match-add-result-${fixture.id}`}
                          size="sm"
                          onClick={() => handleResultSubmit(fixture.id)}
                          className="bg-[#39FF14] text-black hover:bg-[#32E612] text-xs"
                        >
                          Add Result
                        </Button>
                      )}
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
    </div>
  );
};