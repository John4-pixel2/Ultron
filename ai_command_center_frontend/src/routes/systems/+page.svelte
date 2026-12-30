<script>
  import { onMount } from 'svelte';
  import { getAISystemsStatus, connectWebSocket } from '$lib/api/dashboard.js';

  let systems = [];
  let loading = true;
  let wsConnected = false;
  let selectedCategory = 'all';

  const categories = [
    { id: 'all', name: 'All Systems', icon: 'fas fa-th' },
    { id: 'active', name: 'Active', icon: 'fas fa-play-circle' },
    { id: 'testing', name: 'Testing', icon: 'fas fa-flask' },
    { id: 'inactive', name: 'Inactive', icon: 'fas fa-pause-circle' }
  ];

  const systemsData = [
    {
      id: 'dynamic_learning',
      name: 'Dynamic Learning',
      description: 'Adaptive learning loops with skill optimization and knowledge consolidation.',
      status: 'active',
      icon: 'fas fa-brain',
      color: 'indigo',
      capabilities: ['Machine Learning', 'Pattern Recognition', 'Adaptive Algorithms'],
      performance: { cpu: 45, memory: 2.1, uptime: 99.9, successRate: 94 },
      lastUpdate: '2 minutes ago'
    },
    {
      id: 'enhanced_memory',
      name: 'Enhanced Memory',
      description: 'Advanced memory consolidation and retrieval with semantic understanding.',
      status: 'active',
      icon: 'fas fa-database',
      color: 'blue',
      capabilities: ['Semantic Search', 'Memory Consolidation', 'Knowledge Retrieval'],
      performance: { cpu: 38, memory: 1.8, uptime: 99.7, successRate: 96 },
      lastUpdate: '5 minutes ago'
    },
    {
      id: 'research_lab',
      name: 'Research Lab',
      description: 'Scientific tool validation and testing with experimental capabilities.',
      status: 'testing',
      icon: 'fas fa-flask',
      color: 'purple',
      capabilities: ['Tool Testing', 'Experiment Design', 'Validation Framework'],
      performance: { cpu: 52, memory: 3.2, uptime: 98.5, successRate: 91 },
      lastUpdate: '1 hour ago'
    },
    {
      id: 'autonomous_qa',
      name: 'Autonomous QA',
      description: 'Psychology-based user experience testing and quality assurance.',
      status: 'active',
      icon: 'fas fa-search',
      color: 'green',
      capabilities: ['UX Testing', 'Psychology Simulation', 'Bug Detection'],
      performance: { cpu: 41, memory: 2.5, uptime: 99.3, successRate: 93 },
      lastUpdate: '15 minutes ago'
    },
    {
      id: 'security',
      name: 'Security Agent',
      description: 'Real-time security monitoring and threat protection.',
      status: 'active',
      icon: 'fas fa-shield-alt',
      color: 'red',
      capabilities: ['Threat Detection', 'Security Scanning', 'Incident Response'],
      performance: { cpu: 35, memory: 1.5, uptime: 99.9, successRate: 98 },
      lastUpdate: '30 seconds ago'
    }
  ];

  onMount(async () => {
    // Try to get real data first
    try {
      const realData = await getAISystemsStatus();
      if (realData && realData.systems) {
        systems = realData.systems;
      } else {
        systems = systemsData;
      }
    } catch (error) {
      console.error('Failed to fetch systems data:', error);
      systems = systemsData;
    }

    // Set up WebSocket for real-time updates
    const ws = connectWebSocket((data) => {
      if (data.type === 'system_status') {
        systems = systems.map(system =>
          system.id === data.systemId
            ? { ...system, ...data.data }
            : system
        );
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
  });

  function filterSystems() {
    if (selectedCategory === 'all') {
      return systems;
    }
    return systems.filter(system => system.status === selectedCategory);
  }

  function getStatusColor(status) {
    switch (status) {
      case 'active': return 'bg-green-100 text-green-800';
      case 'testing': return 'bg-yellow-100 text-yellow-800';
      case 'inactive': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  }

  function getStatusIcon(status) {
    switch (status) {
      case 'active': return 'fas fa-check-circle';
      case 'testing': return 'fas fa-flask';
      case 'inactive': return 'fas fa-pause-circle';
      default: return 'fas fa-question-circle';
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
    <!-- Header -->
    <div class="flex justify-between items-center mb-6">
        <div>
            <h1 class="text-3xl font-bold text-gray-800">AI Systems</h1>
            <p class="text-gray-600 mt-1">Manage and monitor your AI agent swarm</p>
        </div>
        <div class="flex items-center space-x-2">
            <span class="text-sm text-gray-600">Status:</span>
            {#each categories as category}
                <button
                    class="px-3 py-1 rounded-md text-sm font-medium transition-colors {
                        selectedCategory === category.id
                            ? 'bg-indigo-600 text-white'
                            : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
                    }"
                    on:click={() => selectedCategory = category.id}
                >
                    <i class="{category.icon} mr-1"></i>
                    {category.name}
                </button>
            {/each}
        </div>
    </div>

    {#if loading}
        <div class="flex justify-center items-center h-64">
            <div class="text-lg text-gray-600">Loading AI systems...</div>
        </div>
    {:else}
        <!-- Systems Grid -->
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {#each filterSystems() as system}
                <div class="bg-white rounded-lg shadow-lg hover:shadow-xl transition-shadow duration-200">
                    <!-- System Header -->
                    <div class="p-6 border-b border-gray-200">
                        <div class="flex items-center justify-between mb-4">
                            <div class="flex items-center">
                                <div class="w-12 h-12 bg-{system.color}-100 rounded-lg flex items-center justify-center mr-3">
                                    <i class="{system.icon} text-{system.color}-600 text-xl"></i>
                                </div>
                                <div>
                                    <h3 class="text-lg font-semibold text-gray-800">{system.name}</h3>
                                    <p class="text-sm text-gray-600">Last update: {system.lastUpdate}</p>
                                </div>
                            </div>
                            <div class="{getStatusColor(system.status)} px-2 py-1 rounded-full text-xs font-medium flex items-center">
                                <i class="{getStatusIcon(system.status)} mr-1"></i>
                                {system.status}
                            </div>
                        </div>
                        <p class="text-gray-700">{system.description}</p>
                    </div>

                    <!-- Performance Metrics -->
                    <div class="p-4 bg-gray-50">
                        <h4 class="text-sm font-semibold text-gray-800 mb-3">Performance</h4>
                        <div class="grid grid-cols-2 gap-3">
                            <div class="text-center">
                                <p class="text-xs text-gray-600">CPU</p>
                                <p class="text-lg font-bold text-gray-800">{system.performance.cpu}%</p>
                            </div>
                            <div class="text-center">
                                <p class="text-xs text-gray-600">Memory</p>
                                <p class="text-lg font-bold text-gray-800">{system.performance.memory}GB</p>
                            </div>
                            <div class="text-center">
                                <p class="text-xs text-gray-600">Uptime</p>
                                <p class="text-lg font-bold text-gray-800">{system.performance.uptime}%</p>
                            </div>
                            <div class="text-center">
                                <p class="text-xs text-gray-600">Success</p>
                                <p class="text-lg font-bold text-gray-800">{system.performance.successRate}%</p>
                            </div>
                        </div>
                    </div>

                    <!-- Capabilities -->
                    <div class="p-4">
                        <h4 class="text-sm font-semibold text-gray-800 mb-3">Capabilities</h4>
                        <div class="flex flex-wrap gap-2">
                            {#each system.capabilities as capability}
                                <span class="bg-{system.color}-100 text-{system.color}-800 px-2 py-1 rounded text-xs font-medium">
                                    {capability}
                                </span>
                            {/each}
                        </div>
                    </div>

                    <!-- Actions -->
                    <div class="p-4 border-t border-gray-200 flex justify-between">
                        <a
                            href="/systems/{system.id}"
                            class="text-indigo-600 hover:text-indigo-800 font-medium text-sm"
                        >
                            <i class="fas fa-eye mr-1"></i>
                            View Details
                        </a>
                        <div class="flex space-x-2">
                            <button class="text-gray-600 hover:text-gray-800">
                                <i class="fas fa-cog"></i>
                            </button>
                            <button class="text-green-600 hover:text-green-800">
                                <i class="fas fa-play"></i>
                            </button>
                        </div>
                    </div>
                </div>
            {/each}
        </div>

        <!-- Summary Stats -->
        <div class="mt-8 bg-white rounded-lg shadow p-6">
            <h3 class="text-lg font-semibold text-gray-800 mb-4">System Summary</h3>
            <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
                <div class="text-center">
                    <p class="text-2xl font-bold text-indigo-600">{systems.length}</p>
                    <p class="text-sm text-gray-600">Total Systems</p>
                </div>
                <div class="text-center">
                    <p class="text-2xl font-bold text-green-600">{systems.filter(s => s.status === 'active').length}</p>
                    <p class="text-sm text-gray-600">Active</p>
                </div>
                <div class="text-center">
                    <p class="text-2xl font-bold text-yellow-600">{systems.filter(s => s.status === 'testing').length}</p>
                    <p class="text-sm text-gray-600">Testing</p>
                </div>
                <div class="text-center">
                    <p class="text-2xl font-bold text-gray-600">{Math.round(systems.reduce((sum, s) => sum + s.performance.successRate, 0) / systems.length)}%</p>
                    <p class="text-sm text-gray-600">Avg Success Rate</p>
                </div>
            </div>
        </div>
    {/if}
</div>
