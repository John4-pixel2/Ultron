<!-- Line chart for performance analytics. -->
<script>
  import { onMount } from 'svelte';
  import { Chart, registerables } from 'chart.js';

  let canvas;

  // Mock data for demonstration
  const performanceData = {
    labels: ['00:00', '04:00', '08:00', '12:00', '16:00', '20:00'],
    datasets: [{
        label: 'Response Time (s)',
        data: [0.8, 0.9, 0.7, 0.6, 0.8, 0.7],
        borderColor: 'rgb(59, 130, 246)',
        backgroundColor: 'rgba(59, 130, 246, 0.1)',
        tension: 0.4
    }, {
        label: 'Success Rate (%)',
        data: [94, 92, 95, 96, 94, 95],
        borderColor: 'rgb(34, 197, 94)',
        backgroundColor: 'rgba(34, 197, 94, 0.1)',
        tension: 0.4
    }]
  };

  onMount(() => {
    Chart.register(...registerables); // Register all components
    new Chart(canvas, {
      type: 'line',
      data: performanceData,
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: 'top',
          }
        },
        scales: {
          y: {
            beginAtZero: true
          }
        }
      }
    });
  });
</script>

<canvas bind:this={canvas}></canvas>
