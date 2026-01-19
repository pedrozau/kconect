// Mesh Dashboard JavaScript
let socket;
let servers = [];

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    initializeWebSocket();
    loadMeshStatus();
    loadServers();

    // Refresh every 30 seconds as fallback
    setInterval(loadServers, 30000);
});

// Initialize WebSocket connection
function initializeWebSocket() {
    socket = io();

    socket.on('connect', () => {
        console.log('WebSocket connected');
    });

    socket.on('server_discovered', (data) => {
        console.log('New server discovered:', data);
        loadServers(); // Refresh the list
    });

    socket.on('server_updated', (data) => {
        console.log('Server updated:', data);
        updateServerCard(data);
    });

    socket.on('server_removed', (data) => {
        console.log('Server removed:', data);
        removeServerCard(data.id);
    });

    socket.on('disconnect', () => {
        console.log('WebSocket disconnected');
    });
}

// Load mesh status
async function loadMeshStatus() {
    try {
        const response = await fetch('/api/p2p/mesh/status');
        const data = await response.json();

        document.getElementById('server-name').textContent = data.server_name;
        document.getElementById('server-id').textContent = data.server_id.substring(0, 16) + '...';
        document.getElementById('video-count').textContent = data.local_videos;

    } catch (error) {
        console.error('Error loading mesh status:', error);
    }
}

// Load all servers
async function loadServers() {
    try {
        const response = await fetch('/api/p2p/mesh/servers');
        servers = await response.json();

        document.getElementById('server-count').textContent = servers.length;
        renderServerGrid();

    } catch (error) {
        console.error('Error loading servers:', error);
    }
}

// Render server grid
function renderServerGrid() {
    const grid = document.getElementById('server-grid');

    if (servers.length === 0) {
        grid.innerHTML = `
            <div class="col-span-full text-center py-12 text-slate-400">
                <svg class="w-16 h-16 mx-auto mb-4 opacity-50" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 12a9 9 0 01-9 9m9-9a9 9 0 00-9-9m9 9H3m9 9a9 9 0 01-9-9m9 9c1.657 0 3-4.03 3-9s-1.343-9 3-9m0 18c-1.657 0-3-4.03-3-9s1.343-9 3-9m-9 9a9 9 0 019-9"></path>
                </svg>
                <p class="text-lg">No servers discovered yet</p>
                <p class="text-sm mt-2">Make sure other kconect servers are running on your network</p>
            </div>
        `;
        return;
    }

    grid.innerHTML = servers.map(server => createServerCard(server)).join('');
}

// Create server card HTML
function createServerCard(server) {
    const lastSeen = new Date(server.last_seen);
    const now = new Date();
    const secondsAgo = Math.floor((now - lastSeen) / 1000);

    let statusColor = 'bg-green-500';
    let statusText = 'Online';

    if (secondsAgo > 60) {
        statusColor = 'bg-yellow-500';
        statusText = 'Idle';
    }
    if (secondsAgo > 120) {
        statusColor = 'bg-red-500';
        statusText = 'Offline';
    }

    const timeAgo = formatTimeAgo(secondsAgo);

    return `
        <div class="bg-slate-800 rounded-lg p-6 border border-slate-700 hover:border-primary transition-colors cursor-pointer"
             onclick="showServerDetails(${server.id})" data-server-id="${server.id}">
            <div class="flex items-start justify-between mb-4">
                <div class="flex-1">
                    <h3 class="text-xl font-bold mb-1">${escapeHtml(server.name)}</h3>
                    <p class="text-sm text-slate-400 font-mono">${escapeHtml(server.ip_address)}</p>
                </div>
                <div class="flex items-center gap-2">
                    <div class="w-3 h-3 rounded-full ${statusColor}" title="${statusText}"></div>
                    <span class="text-xs text-slate-400">${statusText}</span>
                </div>
            </div>
            
            <div class="space-y-2 mb-4">
                <div class="flex justify-between text-sm">
                    <span class="text-slate-400">Videos</span>
                    <span class="font-semibold text-primary">${server.video_count}</span>
                </div>
                <div class="flex justify-between text-sm">
                    <span class="text-slate-400">Last Seen</span>
                    <span class="font-semibold">${timeAgo}</span>
                </div>
            </div>
            
            <div class="flex gap-2">
                <a href="${escapeHtml(server.url)}" target="_blank" 
                   onclick="event.stopPropagation()"
                   class="flex-1 bg-primary hover:bg-blue-600 text-white text-center py-2 rounded transition-colors text-sm font-semibold">
                    Connect
                </a>
                <button onclick="event.stopPropagation(); showServerDetails(${server.id})"
                        class="px-4 py-2 bg-slate-700 hover:bg-slate-600 rounded transition-colors text-sm">
                    Details
                </button>
            </div>
        </div>
    `;
}

// Show server details modal
async function showServerDetails(serverId) {
    try {
        const response = await fetch(`/api/p2p/mesh/server/${serverId}`);
        const server = await response.json();

        document.getElementById('modal-server-name').textContent = server.name;
        document.getElementById('modal-connect-btn').href = server.url;

        const content = document.getElementById('modal-content');
        content.innerHTML = `
            <div class="grid grid-cols-2 gap-4">
                <div>
                    <div class="text-slate-400 text-sm mb-1">Server ID</div>
                    <div class="font-mono text-sm break-all">${escapeHtml(server.server_id)}</div>
                </div>
                <div>
                    <div class="text-slate-400 text-sm mb-1">IP Address</div>
                    <div class="font-semibold">${escapeHtml(server.ip_address)}</div>
                </div>
                <div>
                    <div class="text-slate-400 text-sm mb-1">URL</div>
                    <div class="font-mono text-sm break-all">${escapeHtml(server.url)}</div>
                </div>
                <div>
                    <div class="text-slate-400 text-sm mb-1">Video Count</div>
                    <div class="font-semibold text-primary">${server.video_count}</div>
                </div>
                <div>
                    <div class="text-slate-400 text-sm mb-1">Last Seen</div>
                    <div class="font-semibold">${new Date(server.last_seen).toLocaleString()}</div>
                </div>
                <div>
                    <div class="text-slate-400 text-sm mb-1">Capabilities</div>
                    <div class="flex gap-2 flex-wrap">
                        ${Object.keys(server.capabilities).map(cap =>
            `<span class="px-2 py-1 bg-slate-700 rounded text-xs">${cap}</span>`
        ).join('')}
                    </div>
                </div>
            </div>
        `;

        document.getElementById('server-modal').classList.remove('hidden');

    } catch (error) {
        console.error('Error loading server details:', error);
        alert('Failed to load server details');
    }
}

// Close modal
function closeModal(event) {
    if (!event || event.target.id === 'server-modal') {
        document.getElementById('server-modal').classList.add('hidden');
    }
}

// Update a single server card
function updateServerCard(serverData) {
    const card = document.querySelector(`[data-server-id="${serverData.id}"]`);
    if (card) {
        // Find the server in our array and update it
        const index = servers.findIndex(s => s.id === serverData.id);
        if (index !== -1) {
            servers[index] = { ...servers[index], ...serverData };
            renderServerGrid();
        }
    } else {
        // New server, reload all
        loadServers();
    }
}

// Remove a server card
function removeServerCard(serverId) {
    servers = servers.filter(s => s.id !== serverId);
    document.getElementById('server-count').textContent = servers.length;
    renderServerGrid();
}

// Refresh servers manually
function refreshServers() {
    loadServers();
    loadMeshStatus();
}

// Utility: Format time ago
function formatTimeAgo(seconds) {
    if (seconds < 60) return 'Just now';
    if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`;
    if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`;
    return `${Math.floor(seconds / 86400)}d ago`;
}

// Utility: Escape HTML
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
