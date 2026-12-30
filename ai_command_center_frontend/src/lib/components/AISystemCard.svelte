<!-- Card representing a single AI system. -->
<script>
  export let systemName;
  export let description;
  export let status;
  export let icon = 'fas fa-robot';
  export let color = 'indigo';
  export let performance = null;

  const statusClasses = {
    active: 'text-xs bg-green-100 text-green-800 px-2 py-1 rounded',
    testing: 'text-xs bg-yellow-100 text-yellow-800 px-2 py-1 rounded',
    inactive: 'text-xs bg-red-100 text-red-800 px-2 py-1 rounded',
  };

  function handleClick() {
    if (onDetailsClick) {
      onDetailsClick({
        systemName,
        description,
        status,
        icon,
        color,
        performance,
        systemId: systemName.toLowerCase().replace(/\s+/g, '_')
      });
    }
  }

  function getBorderClass(color) {
    const colorMap = {
      'indigo': 'border-l-4 border-indigo-500',
      'blue': 'border-l-4 border-blue-500',
      'purple': 'border-l-4 border-purple-500',
      'green': 'border-l-4 border-green-500',
      'red': 'border-l-4 border-red-500'
    };
    return colorMap[color] || 'border-l-4 border-gray-500';
  }

  function getIconClass(color) {
    const colorMap = {
      'indigo': 'text-indigo-600',
      'blue': 'text-blue-600',
      'purple': 'text-purple-600',
      'green': 'text-green-600',
      'red': 'text-red-600'
    };
    return colorMap[color] || 'text-gray-600';
  }

  function getBgClass(color) {
    const colorMap = {
      'indigo': 'bg-indigo-100',
      'blue': 'bg-blue-100',
      'purple': 'bg-purple-100',
      'green': 'bg-green-100',
      'red': 'bg-red-100'
    };
    return colorMap[color] || 'bg-gray-100';
  }

  function getButtonClass(color) {
    const colorMap = {
      'indigo': 'text-indigo-600 hover:text-indigo-800',
      'blue': 'text-blue-600 hover:text-blue-800',
      'purple': 'text-purple-600 hover:text-purple-800',
      'green': 'text-green-600 hover:text-green-800',
      'red': 'text-red-600 hover:text-red-800'
    };
    return colorMap[color] || 'text-gray-600 hover:text-gray-800';
  }
</script>

<div class="bg-white rounded-lg shadow p-4 card-hover {getBorderClass(color)}">
    <div class="flex items-center mb-3">
        <div class="w-10 h-10 {getBgClass(color)} rounded-lg flex items-center justify-center mr-3">
            <i class="{icon} {getIconClass(color)} text-lg"></i>
        </div>
        <div class="flex-1">
            <h3 class="font-semibold text-gray-800">{systemName}</h3>
            {#if performance}
                <div class="flex items-center text-xs text-gray-600 mt-1">
                    <span class="mr-3">✓ {performance.successRate}% success</span>
                    <span>⚡ {performance.responseTime}s</span>
                </div>
            {/if}
        </div>
    </div>
    <p class="text-sm text-gray-600 mb-3">{description}</p>
    <div class="flex items-center justify-between">
        <span class={statusClasses[status] || statusClasses.inactive}>{status}</span>
        <button
            class="{getButtonClass(color)} text-sm font-medium"
            on:click={handleClick}
        >
            Details →
        </button>
    </div>
</div>
