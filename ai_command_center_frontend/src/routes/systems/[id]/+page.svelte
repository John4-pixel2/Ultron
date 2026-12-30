<script>
  import { onMount } from 'svelte';
  import { page } from '$app/stores';
  import { getSystemOverview, getAISystemsStatus, connectWebSocket } from '$lib/api/dashboard.js';
  import { getSystemById } from '$lib/data/systems.js';

  let systemId;
  let system = null;
  let metrics = null;
  let loading = true;
  let wsConnected = false;

  onMount(() => {
    // Get system ID from URL
    const unsubscribe = page.subscribe(value => {
      systemId = value.params.id;
      system = getSystemById(systemId);
      if (system) {
        metrics = system.performance;
      }
    });
    'enhanced_memory': {
      name: 'Enhanced Memory',
      description: 'Advanced memory consolidation and retrieval with semantic understanding.',
      icon: 'fas fa-database',
      color: 'blue',
      capabilities: ['Semantic Search', 'Memory Consolidation', 'Knowledge Retrieval', 'Context Management'],
      performance: { cpu: 38, memory: 1.8, uptime: 99.7, successRate: 96 },
      recentActions: [
        { action: 'Memory index updated', time: '10 min ago', status: 'success' },
        { action: 'New knowledge stored', time: '30 min ago', status: 'success' },
        { action: 'Cache optimized', time: '1 hour ago', status: 'info' }
      ]
    },
    'research_lab': {
      name: 'Research Lab',
      description: 'Scientific tool validation and testing with experimental capabilities.',
      icon: 'fas fa-flask',
      color: 'purple',
      capabilities: ['Tool Testing', 'Experiment Design', 'Validation Framework', 'Research Analytics'],
      performance: { cpu: 52, memory: 3.2, uptime: 98.5, successRate: 91 },
      recentActions: [
        { action: 'New tool validated', time: '15 min ago', status: 'success' },
        { action: 'Experiment completed', time: '45 min ago', status: 'success' },
        { action: 'Testing framework updated', time: '2 hours ago', status: 'warning' }
      ]
    },
    'autonomous_qa': {
      name: 'Autonomous QA',
      description: 'Psychology-based user experience testing and quality assurance.',
      icon: 'fas fa-search',
      color: 'green',
      capabilities: ['UX Testing', 'Psychology Simulation', 'Bug Detection', 'Quality Metrics'],
      performance: { cpu: 41, memory: 2.5, uptime: 99.3, successRate: 93 },
      recentActions: [
        { action: 'UX issue detected', time: '20 min ago', status: 'warning' },
        { action: 'Test suite completed', time: '1 hour ago', status: 'success' },
        { action: 'New psychology model trained', time: '3 hours ago', status: 'success' }
      ]
    },
    'security': {
      name: 'Security Agent',
      description: 'Real-time security monitoring and threat protection.',
      icon: 'fas fa-shield-alt',
      color: 'red',
      capabilities: ['Threat Detection', 'Security Scanning', 'Incident Response', 'Compliance Monitoring'],
      performance: { cpu: 35, memory: 1.5, uptime: 99.9, successRate: 98 },
      recentActions: [
        { action: 'Security scan completed', time: '5 min ago', status: 'success' },
        { action: 'Threat neutralized', time: '2 hours ago', status: 'success' },
        { action: 'Security policy updated', time: '4 hours ago', status: 'info' }
      ]
    }
  };

  onMount(() => {
    // Get system ID from URL
    const unsubscribe = page.subscribe(value => {
      systemId = value.params.id;
      system = systemDetails[systemId] || null;
    });

    // Set up WebSocket for real-time updates
    const ws = connectWebSocket((data) => {
      if (data.type === 'system_status' && data.systemId === systemId) {
        if (system) {
          system = { ...system, ...data.data };
        }
      }
    });

    if (ws) {
      ws.onopen = () => {
        wsConnected = true;
      };

      ws.onclose = () => {
        wsConnected = false;
      };
    }

    loading = false;

    return () => unsubscribe();
  });

  function getStatusColor(status) {
    switch (status) {
      case 'success': return 'text-green-600 bg-green-100';
      case 'warning': return 'text-yellow-600 bg-yellow-100';
      case 'error': return 'text-red-600 bg-red-100';
      default: return 'text-gray-600 bg-gray-100';
    }
  }

  function getCapabilityColor(color) {
    switch (color) {
      case 'indigo': return 'bg-indigo-100 text-indigo-800';
      case 'blue': return 'bg-blue-100 text-blue-800';
      case 'purple': return 'bg-purple-100 text-purple-800';
      case 'green': return 'bg-green-100 text-green-800';
      case 'red': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  }
</script>

<!-- Navigation -->
<nav class="bg-white shadow-md mb-6">
    <div class="container mx-auto px-4">
        <div class="flex justify-between items-center h-16">
            <div class="flex items-center space-x-8">
                <div class="flex items-center">
                    <i class="fas fa-brain text-indigo-600 text-xl mr-2"></i>
                    <span class="font-bold text-xl text-gray-800">Master Sommelier</span>
                </div>
                <div class="hidden md:flex space-x-6">
                    <a href="/" class="text-gray-700 hover:text-indigo-600 px-3 py-2 rounded-md text-sm font-medium transition-colors">
                        <i class="fas fa-tachometer-alt mr-1"></i>
                        Dashboard
                    </a>
                    <a href="/systems" class="text-indigo-600 border-b-2 border-indigo-600 px-3 py-2 rounded-md text-sm font-medium transition-colors">
                        <i class="fas fa-robot mr-1"></i>
                        AI Systems
                    </a>
                    <a href="/analytics" class="text-gray-700 hover:text-indigo-600 px-3 py-2 rounded-md text-sm font-medium transition-colors">
                        <i class="fas fa-chart-line mr-1"></i>
                        Analytics
                    </a>
                    <a href="/settings" class="text-gray-700 hover:text-indigo-600 px-3 py-2 rounded-md text-sm font-medium transition-colors">
                        <i class="fas fa-cog mr-1"></i>
                        Settings
                    </a>
                </div>
            </div>
            <div class="flex items-center space-x-4">
                <div class="flex items-center">
                    <div class="w-2 h-2 {wsConnected ? 'bg-green-500' : 'bg-red-500'} rounded-full mr-2"></div>
                    <span class="text-xs text-gray-600">{wsConnected ? 'Live' : 'Offline'}</span>
                </div>
                <button class="text-gray-500 hover:text-gray-700">
                    <i class="fas fa-bell text-lg"></i>
                </button>
                <div class="flex items-center">
                    <div class="w-8 h-8 bg-indigo-600 rounded-full flex items-center justify-center text-white text-sm font-medium">
                        A
                    </div>
                </div>
            </div>
        </div>
    </div>
</nav>

<div class="container mx-auto px-4 py-6">
    {#if loading}
        <div class="flex justify-center items-center h-64">
            <div class="text-lg text-gray-600">Loading system details...</div>
        </div>
    {:else if system}
        <!-- System Header -->
        <div class="bg-white rounded-lg shadow-lg p-6 mb-6">
            <div class="flex items-center justify-between mb-4">
                <div class="flex items-center">
                    <div class="w-16 h-16 bg-{system.color}-100 rounded-lg flex items-center justify-center mr-4">
                        <i class="{system.icon} text-{system.color}-600 text-2xl"></i>
                    </div>
                    <div>
                        <h1 class="text-3xl font-bold text-gray-800">{system.name}</h1>
                        <p class="text-gray-600 mt-1">{system.description}</p>
                    </div>
                </div>
                <div class="text-right">
                    <div class="text-sm text-gray-600">System Status</div>
                    <div class="text-lg font-semibold text-green-600">Active</div>
                </div>
            </div>
        </div>

        <!-- Performance Metrics -->
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
            <div class="bg-white rounded-lg shadow p-4">
                <div class="flex items-center justify-between">
                    <div>
                        <p class="text-sm text-gray-600">CPU Usage</p>
                        <p class="text-2xl font-bold text-gray-800">{system.performance.cpu}%</p>
                    </div>
                    <i class="fas fa-microchip text-2xl text-gray-400"></i>
                </div>
            </div>

            <div class="bg-white rounded-lg shadow p-4">
                <div class="flex items-center justify-between">
                    <div>
                        <p class="text-sm text-gray-600">Memory</p>
                        <p class="text-2xl font-bold text-gray-800">{system.performance.memory}GB</p>
                    </div>
                    <i class="fas fa-memory text-2xl text-gray-400"></i>
                </div>
            </div>

            <div class="bg-white rounded-lg shadow p-4">
                <div class="flex items-center justify-between">
                    <div>
                        <p class="text-sm text-gray-600">Uptime</p>
                        <p class="text-2xl font-bold text-gray-800">{system.performance.uptime}%</p>
                    </div>
                    <i class="fas fa-clock text-2xl text-gray-400"></i>
                </div>
            </div>

            <div class="bg-white rounded-lg shadow p-4">
                <div class="flex items-center justify-between">
                    <div>
                        <p class="text-sm text-gray-600">Success Rate</p>
                        <p class="text-2xl font-bold text-gray-800">{system.performance.successRate}%</p>
                    </div>
                    <i class="fas fa-chart-line text-2xl text-gray-400"></i>
                </div>
            </div>
        </div>

        <!-- Capabilities -->
        <div class="bg-white rounded-lg shadow p-6 mb-6">
            <h2 class="text-xl font-semibold text-gray-800 mb-4">Capabilities</h2>
            <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
                {#each system.capabilities as capability}
                    <div class="{getCapabilityColor(system.color)} px-3 py-2 rounded-lg text-center">
                        <span class="text-sm font-medium">{capability}</span>
                    </div>
                {/each}
            </div>
        </div>

        <!-- Recent Actions -->
        <div class="bg-white rounded-lg shadow p-6">
            <h2 class="text-xl font-semibold text-gray-800 mb-4">Recent Actions</h2>
            <div class="space-y-3">
                {#each system.recentActions as action}
                    <div class="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                        <div class="flex items-center">
                            <div class="w-2 h-2 {getStatusColor(action.status)} rounded-full mr-3"></div>
                            <div>
                                <p class="font-medium text-gray-800">{action.action}</p>
                                <p class="text-sm text-gray-600">{action.time}</p>
                            </div>
                        </div>
                        <div class="{getStatusColor(action.status)} px-2 py-1 rounded text-xs font-medium">
                            {action.status}
                        </div>
                    </div>
                {/each}
            </div>
        </div>
    {:else}
        <div class="flex justify-center items-center h-64">
            <div class="text-center">
                <i class="fas fa-exclamation-triangle text-4xl text-yellow-500 mb-4"></i>
                <h2 class="text-xl font-semibold text-gray-800 mb-2">System Not Found</h2>
                <p class="text-gray-600">The AI system "{systemId}" was not found.</p>
                <a href="/systems" class="text-indigo-600 hover:text-indigo-800 mt-4 inline-block">
                    <i class="fas fa-arrow-left mr-1"></i>
                    Back to AI Systems
                </a>
            </div>
        </div>
    {/if}
</div>
