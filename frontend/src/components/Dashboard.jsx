import React, { useState, useEffect } from 'react';
import { vmApi } from '../api/proxmox';
import VMCard from './VMCard';
import { Server, Plus, Loader, Monitor } from 'lucide-react';

const Dashboard = () => {
    const [vms, setVms] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');
    const [isCreating, setIsCreating] = useState(false);
    const [newVmName, setNewVmName] = useState('');

    const fetchVMs = async () => {
        try {
            setLoading(true);
            const data = await vmApi.getVMs();
            setVms(data);
            setError('');
        } catch (err) {
            setError('Failed to fetch VMs. Ensure the backend is running.');
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchVMs();
        const interval = setInterval(fetchVMs, 5000); // Auto refresh every 5 seconds
        return () => clearInterval(interval);
    }, []);

    const handleAction = async (vmid, action) => {
        try {
            switch(action) {
                case 'start': await vmApi.startVM(vmid); break;
                case 'stop': await vmApi.stopVM(vmid); break;
                case 'pause': await vmApi.pauseVM(vmid); break;
                case 'resume': await vmApi.resumeVM(vmid); break;
                case 'reboot': await vmApi.rebootVM(vmid); break;
                case 'delete': await vmApi.deleteVM(vmid); break;
            }
            fetchVMs();
        } catch (err) {
            alert(`Failed to ${action} VM ${vmid}`);
        }
    };

    const handleCreate = async (e) => {
        e.preventDefault();
        if (!newVmName) return;
        setIsCreating(true);
        try {
            // Mock backend create call
            const response = await fetch('http://localhost:8000/vm/create', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ name: newVmName, memory: 2048, cores: 1 })
            });
            if (response.ok) {
                setNewVmName('');
                fetchVMs();
            } else {
                alert('Failed to create VM');
            }
        } catch (err) {
            alert('Failed to create VM');
        } finally {
            setIsCreating(false);
        }
    };

    return (
        <div className="min-h-screen bg-[#12121c] text-white p-8">
            <header className="mb-10 flex justify-between items-center bg-[#1e1e2d] p-6 rounded-2xl shadow-xl border border-gray-800">
                <div className="flex items-center gap-3">
                    <Server size={32} className="text-indigo-500" />
                    <h1 className="text-3xl font-extrabold bg-clip-text text-transparent bg-gradient-to-r from-indigo-400 to-purple-500">
                        SigmaVM Platform
                    </h1>
                </div>
                
                <form onSubmit={handleCreate} className="flex gap-2">
                    <input 
                        type="text" 
                        value={newVmName}
                        onChange={(e) => setNewVmName(e.target.value)}
                        placeholder="New VM Name" 
                        className="bg-gray-800 border border-gray-700 rounded px-4 py-2 focus:outline-none focus:border-indigo-500 transition"
                    />
                    <button type="submit" disabled={isCreating} className="bg-indigo-600 hover:bg-indigo-500 px-4 py-2 rounded font-semibold transition flex items-center gap-2 disabled:opacity-50">
                        {isCreating ? <Loader className="animate-spin" size={20} /> : <Plus size={20} />}
                        Create VM
                    </button>
                </form>
            </header>

            {error && <div className="bg-red-500/20 text-red-300 p-4 rounded mb-6 border border-red-500/50">{error}</div>}

            {loading && vms.length === 0 ? (
                <div className="flex justify-center items-center h-64">
                    <Loader className="animate-spin text-indigo-500" size={48} />
                </div>
            ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
                    {vms.map(vm => (
                        <VMCard key={vm.vmid} vm={vm} onAction={handleAction} />
                    ))}
                    {vms.length === 0 && !loading && (
                        <div className="col-span-full text-center text-gray-500 py-12">
                            <Monitor size={48} className="mx-auto text-gray-700 mb-4" />
                            <p className="text-xl">No VMs found. Create one to get started!</p>
                        </div>
                    )}
                </div>
            )}
        </div>
    );
};

export default Dashboard;
