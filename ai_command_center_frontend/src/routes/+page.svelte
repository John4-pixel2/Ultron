<script>
  import { onMount, onDestroy } from 'svelte';
  import QuickStatCard from '$lib/components/QuickStatCard.svelte';
  import AISystemCard from '$lib/components/AISystemCard.svelte';
  import PerformanceChart from '$lib/components/PerformanceChart.svelte';
  import ActivityItem from '$lib/components/ActivityItem.svelte';
  import { getSystemOverview, getAISystemsStatus, getRecentActivity, getPerformanceMetrics, connectWebSocket, getWebSocketStatus } from '$lib/api/dashboard.js';
  import { getAllSystems, getSystemById } from '$lib/data/systems.js';

  // Reactive state for real data
  let overview = {
    aiSystemsCount: 5,
    activeTasks: 12,
    successRate: 0.94,
    avgResponseTime: 0.8
  };

  // Use dynamic systems data
  let aiSystems = getAllSystems();

  let recentActivity = [
    { id: 'act_1', message: 'Skill optimization completed', timestamp: '2 min ago', type: 'success' },
    { id: 'act_2', message: 'Documentation discovered', timestamp: '15 min ago', type: 'info' },
    { id: 'act_3', message: 'New skill acquired: Advanced Python Patterns', timestamp: '1 hour ago', type: 'learning' },
    { id: 'act_4', message: 'Security vulnerability fixed', timestamp: '2 hours ago', type: 'security' },
    { id: 'act_5', message: 'Performance optimization applied', timestamp: '3 hours ago', type: 'performance' }
  ];

  let performanceData = {};
  let loading = false;
  let error = null;
  let refreshInterval;
  let selectedSystem = null;
  let showModal = false;
  let wsConnected = false;

  // Fetch real data on component mount
  async function fetchData() {
    try {
      loading = true;
      error = null;

      // Add timeout to prevent hanging
      const timeout = new Promise((_, reject) =>
        setTimeout(() => reject(new Error('Request timeout')), 5000)
      );

      const [overviewData, systemsData, activityData, perfData] = await Promise.all([
        Promise.race([getSystemOverview(), timeout]),
        Promise.race([getAISystemsStatus(), timeout]),
        Promise.race([getRecentActivity(), timeout]),
        Promise.race([getPerformanceMetrics(), timeout])
      ]);

      if (overviewData) overview = overviewData;
      if (systemsData) aiSystems = systemsData.systems || aiSystems;
      if (activityData) recentActivity = activityData.activities || recentActivity;
      if (perfData) performanceData = perfData;

    } catch (err) {
      error = err.message;
      console.error('Failed to fetch dashboard data:', err);
    } finally {
      loading = false;
    }
  }

  // Set up WebSocket for real-time updates
  function setupWebSocket() {
    const ws = connectWebSocket((data) => {
      if (data.type === 'metrics_update') {
        overview = { ...overview, ...data.data };
      }

      if (data.type === 'system_status') {
        // Update individual system status
        aiSystems = aiSystems.map(system =>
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
  }

  // Show system details modal
  function showSystemDetails(system) {
    selectedSystem = system;
    showModal = true;
  }

  // Close modal
  function closeModal() {
    showModal = false;
    selectedSystem = null;
  }

  // Initialize on mount
  onMount(() => {
    // Try to fetch real data in background
    setTimeout(() => {
      fetchData();
    }, 1000);

    setupWebSocket();

    // Refresh data every 30 seconds
    refreshInterval = setInterval(fetchData, 30000);
  });

  // Cleanup on destroy
  onDestroy(() => {
    if (refreshInterval) {
      clearInterval(refreshInterval);
    }
  });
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
                    <a href="/systems" class="text-gray-700 hover:text-indigo-600 px-3 py-2 rounded-md text-sm font-medium transition-colors">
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
    <!-- Quick Stats Section -->
    <section class="mb-6">
        <h2 class="text-lg font-semibold text-gray-800 mb-4">System Overview</h2>
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <QuickStatCard label="AI Systems" value={overview.aiSystemsCount} icon="fas fa-brain" />
            <QuickStatCard label="Active Tasks" value={overview.activeTasks} icon="fas fa-tasks" />
            <QuickStatCard label="Success Rate" value={`${(overview.successRate * 100).toFixed(0)}%`} icon="fas fa-chart-line" />
            <QuickStatCard label="Response Time" value={`${overview.avgResponseTime}s`} icon="fas fa-tachometer-alt" />
        </div>
    </section>

    <!-- AI Systems Grid -->
    <section class="mb-6">
        <h2 class="text-lg font-semibold text-gray-800 mb-4">AI Systems</h2>
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {#each aiSystems as system}
                <AISystemCard
                  systemName={system.name}
                  description={system.description}
                  status={system.status}
                  icon={system.icon}
                  color={system.color}
                  performance={system.performance}
                  onDetailsClick={showSystemDetails}
                />
            {/each}
        </div>
    </section>

    <!-- Performance Chart -->
    <section class="mb-6">
        <h2 class="text-lg font-semibold text-gray-800 mb-4">Performance Analytics</h2>
        <div class="bg-white rounded-lg shadow p-4">
            <PerformanceChart />
        </div>
    </section>

    <!-- Recent Activity -->
    <section>
        <h2 class="text-lg font-semibold text-gray-800 mb-4">Recent Activity</h2>
        <div class="bg-white rounded-lg shadow">
            {#each recentActivity as activity}
                <ActivityItem activity={activity} />
            {/each}
        </div>
    </section>
</div>

<!-- System Details Modal -->
{#if showModal}
    <div class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50" on:click={closeModal}>
        <div class="bg-white rounded-lg shadow-xl p-6 m-4 max-w-2xl w-full max-h-screen overflow-y-auto" on:click|stopPropagation>
            <div class="flex justify-between items-center mb-4">
                <h2 class="text-2xl font-bold text-gray-800">
                    <i class="fas fa-robot text-indigo-600 mr-3"></i>
                    {selectedSystem?.systemName}
                </h2>
                <button
                    class="text-gray-500 hover:text-gray-700 text-2xl"
                    on:click={closeModal}
                >
                    ×
                </button>
            </div>

            <div class="mb-6">
                <span class="text-xs bg-green-100 text-green-800 px-2 py-1 rounded">
                    {selectedSystem?.status}
                </span>
                <p class="text-gray-600 mt-2">{selectedSystem?.description}</p>
            </div>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
                <div class="bg-gray-50 p-4 rounded">
                    <h3 class="font-semibold text-gray-800 mb-2">Performance</h3>
                    <div class="space-y-2">
                        <div class="flex justify-between">
                            <span class="text-sm text-gray-600">Success Rate</span>
                            <span class="text-sm font-medium">{selectedSystem?.performance?.successRate || 94}%</span>
                        </div>
                        <div class="flex justify-between">
                            <span class="text-sm text-gray-600">Avg Response</span>
                            <span class="text-sm font-medium">{selectedSystem?.performance?.responseTime || 0.8}s</span>
                        </div>
                        <div class="flex justify-between">
                            <span class="text-sm text-gray-600">Uptime</span>
                            <span class="text-sm font-medium">99.9%</span>
                        </div>
                    </div>
                </div>

                <div class="bg-gray-50 p-4 rounded">
                    <h3 class="font-semibold text-gray-800 mb-2">Resources</h3>
                    <div class="space-y-2">
                        <div class="flex justify-between">
                            <span class="text-sm text-gray-600">CPU Usage</span>
                            <span class="text-sm font-medium">{selectedSystem?.performance?.cpu || 45}%</span>
                        </div>
                        <div class="flex justify-between">
                            <span class="text-sm text-gray-600">Memory</span>
                            <span class="text-sm font-medium">{selectedSystem?.performance?.memory || 2.1}GB</span>
                        </div>
                        <div class="flex justify-between">
                            <span class="text-sm text-gray-600">Tasks</span>
                            <span class="text-sm font-medium">12 active</span>
                        </div>
                    </div>
                </div>
            </div>

            <div class="mb-6">
                <h3 class="font-semibold text-gray-800 mb-2">Recent Actions</h3>
                <div class="space-y-2">
                    <div class="flex items-center text-sm">
                        <i class="fas fa-check-circle text-green-500 mr-2"></i>
                        <span>System optimization completed</span>
                        <span class="text-gray-500 ml-auto">5 min ago</span>
                    </div>
                    <div class="flex items-center text-sm">
                        <i class="fas fa-sync text-blue-500 mr-2"></i>
                        <span>Configuration updated</span>
                        <span class="text-gray-500 ml-auto">1 hour ago</span>
                    </div>
                    <div class="flex items-center text-sm">
                        <i class="fas fa-shield-alt text-green-500 mr-2"></i>
                        <span>Security scan passed</span>
                        <span class="text-gray-500 ml-auto">2 hours ago</span>
                    </div>
                </div>
            </div>

            <div class="flex justify-end space-x-3">
                <button
                    class="px-4 py-2 bg-gray-200 text-gray-800 rounded hover:bg-gray-300"
                    on:click={closeModal}
                >
                    Close
                </button>
                <button class="px-4 py-2 bg-indigo-600 text-white rounded hover:bg-indigo-700">
                    Configure System
                </button>
            </div>
        </div>
    </div>
{/if}
