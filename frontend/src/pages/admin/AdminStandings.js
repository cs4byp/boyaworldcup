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

export const AdminStandings = () => {
  const [standings, setStandings] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [formData, setFormData] = useState({
    group: 'A',
    team: '',
    played: 0,
    won: 0,
    draw: 0,
    lost: 0,
    goals_for: 0,
    goals_against: 0,
    goal_diff: 0,
    points: 0
  });

  useEffect(() => {
    fetchStandings();
  }, []);

  const fetchStandings = async () => {
    try {
      const { data } = await axios.get(`${API}/standings`, { withCredentials: true });
      setStandings(data);
    } catch (error) {
      toast.error('Gagal memuat data standings');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const calculatedData = {
      ...formData,
      goal_diff: formData.goals_for - formData.goals_against,
      points: (formData.won * 3) + formData.draw
    };
    try {
      if (editingId) {
        await axios.put(`${API}/standings/${editingId}`, calculatedData, { withCredentials: true });
        toast.success('Standing berhasil diupdate');
      } else {
        await axios.post(`${API}/standings`, calculatedData, { withCredentials: true });
        toast.success('Standing berhasil ditambahkan');
      }
      resetForm();
      fetchStandings();
    } catch (error) {
      toast.error('Gagal menyimpan standing');
    }
  };

  const handleEdit = (standing) => {
    setFormData(standing);
    setEditingId(standing.id);
    setShowForm(true);
  };

  const handleDelete = async (id) => {
    if (window.confirm('Yakin ingin menghapus standing ini?')) {
      try {
        await axios.delete(`${API}/standings/${id}`, { withCredentials: true });
        toast.success('Standing berhasil dihapus');
        fetchStandings();
      } catch (error) {
        toast.error('Gagal menghapus standing');
      }
    }
  };

  const resetForm = () => {
    setFormData({
      group: 'A',
      team: '',
      played: 0,
      won: 0,
      draw: 0,
      lost: 0,
      goals_for: 0,
      goals_against: 0,
      goal_diff: 0,
      points: 0
    });
    setEditingId(null);
    setShowForm(false);
  };

  const groupByGroup = (standings) => {
    const grouped = {};
    standings.forEach((standing) => {
      if (!grouped[standing.group]) {
        grouped[standing.group] = [];
      }
      grouped[standing.group].push(standing);
    });
    return grouped;
  };

  const groupedStandings = groupByGroup(standings);

  return (
    <div className="p-8">
      <div className="flex items-center justify-between mb-8">
        <h1 className="text-4xl font-[900] uppercase tracking-tighter text-white font-['Barlow_Condensed']">
          Kelola Standings
        </h1>
        <Button
          data-testid="add-standing-button"
          onClick={() => setShowForm(!showForm)}
          className="bg-[#39FF14] text-black font-bold uppercase tracking-tight rounded-sm px-6 py-3 hover:bg-[#32E612] transition-colors focus:ring-2 focus:ring-white/50 flex items-center space-x-2"
        >
          {showForm ? <X className="w-5 h-5" /> : <Plus className="w-5 h-5" />}
          <span>{showForm ? 'Tutup' : 'Tambah Standing'}</span>
        </Button>
      </div>

      {showForm && (
        <div className="bg-[#12121A] border border-white/10 rounded-sm p-6 mb-8">
          <h2 className="text-2xl font-bold uppercase text-white font-['Barlow_Condensed'] mb-6">
            {editingId ? 'Edit Standing' : 'Tambah Standing Baru'}
          </h2>
          <form onSubmit={handleSubmit} className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div>
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2">Group</Label>
              <Select value={formData.group} onValueChange={(value) => setFormData({...formData, group: value})}>
                <SelectTrigger data-testid="standing-group-select" className="bg-black border-white/20 text-white">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H'].map(group => (
                    <SelectItem key={group} value={group}>{group}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="md:col-span-2">
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2">Team</Label>
              <Input
                data-testid="standing-team-input"
                value={formData.team}
                onChange={(e) => setFormData({...formData, team: e.target.value})}
                className="bg-black border-white/20 text-white"
                placeholder="Team name"
                required
              />
            </div>

            <div>
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2">Played</Label>
              <Input
                data-testid="standing-played-input"
                type="number"
                value={formData.played}
                onChange={(e) => setFormData({...formData, played: parseInt(e.target.value) || 0})}
                className="bg-black border-white/20 text-white"
                min="0"
                required
              />
            </div>

            <div>
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2">Won</Label>
              <Input
                data-testid="standing-won-input"
                type="number"
                value={formData.won}
                onChange={(e) => setFormData({...formData, won: parseInt(e.target.value) || 0})}
                className="bg-black border-white/20 text-white"
                min="0"
                required
              />
            </div>

            <div>
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2">Draw</Label>
              <Input
                data-testid="standing-draw-input"
                type="number"
                value={formData.draw}
                onChange={(e) => setFormData({...formData, draw: parseInt(e.target.value) || 0})}
                className="bg-black border-white/20 text-white"
                min="0"
                required
              />
            </div>

            <div>
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2">Lost</Label>
              <Input
                data-testid="standing-lost-input"
                type="number"
                value={formData.lost}
                onChange={(e) => setFormData({...formData, lost: parseInt(e.target.value) || 0})}
                className="bg-black border-white/20 text-white"
                min="0"
                required
              />
            </div>

            <div>
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2">Goals For</Label>
              <Input
                data-testid="standing-gf-input"
                type="number"
                value={formData.goals_for}
                onChange={(e) => setFormData({...formData, goals_for: parseInt(e.target.value) || 0})}
                className="bg-black border-white/20 text-white"
                min="0"
                required
              />
            </div>

            <div>
              <Label className="text-white font-bold uppercase text-xs tracking-wider mb-2">Goals Against</Label>
              <Input
                data-testid="standing-ga-input"
                type="number"
                value={formData.goals_against}
                onChange={(e) => setFormData({...formData, goals_against: parseInt(e.target.value) || 0})}
                className="bg-black border-white/20 text-white"
                min="0"
                required
              />
            </div>

            <div className="md:col-span-3 flex space-x-4">
              <Button
                type="submit"
                data-testid="standing-submit-button"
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

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {Object.keys(groupedStandings).sort().map((group) => (
          <div key={group} className="bg-[#12121A] border border-white/10 rounded-sm overflow-hidden">
            <div className="bg-[#1C1C26] px-6 py-4 border-b border-white/10">
              <h3 className="text-2xl font-bold uppercase text-white font-['Barlow_Condensed']">Grup {group}</h3>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="border-b border-white/20">
                    <th className="text-xs uppercase tracking-wider text-[#A0A0AB] py-3 px-4 font-bold">Team</th>
                    <th className="text-xs uppercase tracking-wider text-[#A0A0AB] py-3 px-4 text-center font-bold">Pts</th>
                    <th className="text-xs uppercase tracking-wider text-[#A0A0AB] py-3 px-4 font-bold">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {groupedStandings[group].sort((a, b) => b.points - a.points).map((standing) => (
                    <tr key={standing.id} data-testid={`standing-row-${standing.id}`} className="border-b border-white/10 hover:bg-white/5">
                      <td className="py-3 px-4 text-white font-bold uppercase">{standing.team}</td>
                      <td className="py-3 px-4 text-center text-[#39FF14] font-bold">{standing.points}</td>
                      <td className="py-3 px-4">
                        <div className="flex space-x-2">
                          <Button
                            data-testid={`standing-edit-${standing.id}`}
                            size="sm"
                            onClick={() => handleEdit(standing)}
                            className="bg-white/10 text-white hover:bg-white/20"
                          >
                            <Edit className="w-4 h-4" />
                          </Button>
                          <Button
                            data-testid={`standing-delete-${standing.id}`}
                            size="sm"
                            onClick={() => handleDelete(standing.id)}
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
        ))}
      </div>
    </div>
  );
};