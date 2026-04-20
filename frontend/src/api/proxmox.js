import axios from 'axios';

const API_URL = 'http://localhost:8000';

export const vmApi = {
    getVMs: async () => {
        const response = await axios.get(`${API_URL}/vm/`);
        return response.data.data;
    },
    getVMStatus: async (vmid) => {
        const response = await axios.get(`${API_URL}/vm/${vmid}/status`);
        return response.data.data;
    },
    startVM: async (vmid) => {
        return await axios.post(`${API_URL}/vm/${vmid}/start`);
    },
    stopVM: async (vmid) => {
        return await axios.post(`${API_URL}/vm/${vmid}/stop`);
    },
    pauseVM: async (vmid) => {
        return await axios.post(`${API_URL}/vm/${vmid}/pause`);
    },
    resumeVM: async (vmid) => {
        return await axios.post(`${API_URL}/vm/${vmid}/resume`);
    },
    rebootVM: async (vmid) => {
        return await axios.post(`${API_URL}/vm/${vmid}/reboot`);
    },
    deleteVM: async (vmid) => {
        return await axios.delete(`${API_URL}/vm/${vmid}`);
    }
};
