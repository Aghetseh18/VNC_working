import React from 'react';
import { Play, Square, Pause, RotateCcw, Monitor, Trash2 } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

const VMCard = ({ vm, onAction }) => {
    const navigate = useNavigate();

    const handleConsoleClick = () => {
        navigate(`/console/${vm.vmid}`);
    };

    const getStatusColor = (status) => {
        switch(status) {
            case 'running': return 'bg-green-500';
            case 'stopped': return 'bg-red-500';
            case 'paused': return 'bg-yellow-500';
            default: return 'bg-gray-500';
        }
    };

    return (
        <div className="glass-panel p-5 flex flex-col gap-4 transform transition hover:scale-105">
            <div className="flex justify-between items-center border-b border-gray-700 pb-3">
                <h3 className="text-xl font-bold text-white flex items-center gap-2">
                    <Monitor size={20} className="text-blue-400" />
                    {vm.name}
                </h3>
                <div className="flex items-center gap-2">
                    <div className={`w-3 h-3 rounded-full ${getStatusColor(vm.status)} shadow-lg`}></div>
                    <span className="text-sm uppercase tracking-wide text-gray-300">{vm.status}</span>
                </div>
            </div>
            
            <div className="flex flex-col gap-1 text-sm text-gray-400 mb-2">
                <p>VMID: <span className="text-white">{vm.vmid}</span></p>
                <p>Memory: <span className="text-white">{(vm.maxmem / (1024*1024)).toFixed(0)} MB</span></p>
                <p>CPU Usage: <span className="text-white">{(vm.cpu * 100).toFixed(1)}%</span></p>
                <p>Uptime: <span className="text-white">{vm.uptime}s</span></p>
            </div>

            <div className="flex flex-wrap gap-2 mt-auto">
                {vm.status !== 'running' && (
                    <button onClick={() => onAction(vm.vmid, 'start')} className="p-2 bg-green-600 hover:bg-green-500 rounded flex items-center gap-1 transition" title="Start">
                        <Play size={16} /> 
                    </button>
                )}
                {vm.status === 'running' && (
                    <>
                        <button onClick={() => onAction(vm.vmid, 'stop')} className="p-2 bg-red-600 hover:bg-red-500 rounded flex items-center gap-1 transition" title="Stop">
                            <Square size={16} /> 
                        </button>
                        <button onClick={() => onAction(vm.vmid, 'pause')} className="p-2 bg-yellow-600 hover:bg-yellow-500 rounded flex items-center gap-1 transition" title="Pause">
                            <Pause size={16} /> 
                        </button>
                        <button onClick={() => onAction(vm.vmid, 'reboot')} className="p-2 bg-blue-600 hover:bg-blue-500 rounded flex items-center gap-1 transition" title="Reboot">
                            <RotateCcw size={16} /> 
                        </button>
                        <button onClick={handleConsoleClick} className="flex-1 py-2 px-3 bg-indigo-600 hover:bg-indigo-500 rounded font-semibold text-white transition flex justify-center items-center gap-2">
                            <Monitor size={16} /> Console
                        </button>
                    </>
                )}
                {vm.status === 'paused' && (
                    <button onClick={() => onAction(vm.vmid, 'resume')} className="p-2 bg-green-600 hover:bg-green-500 rounded flex items-center gap-1 transition" title="Resume">
                        <Play size={16} /> 
                    </button>
                )}
            </div>
            
            {vm.status === 'stopped' && (
                <button onClick={() => onAction(vm.vmid, 'delete')} className="w-full mt-2 py-2 px-3 border border-red-600 text-red-500 hover:bg-red-600 rounded hover:text-white transition flex justify-center items-center gap-2" title="Delete">
                    <Trash2 size={16} /> Delete VM
                </button>
            )}
        </div>
    );
};

export default VMCard;
