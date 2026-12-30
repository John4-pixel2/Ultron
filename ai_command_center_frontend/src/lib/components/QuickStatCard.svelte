<!-- Displays a single key metric. -->
<script>
  export let label;
  export let value;
  export let icon;
</script>

<div class="bg-white rounded-lg shadow p-4 card-hover">
    <div class="flex items-center justify-between">
        <div>
            <p class="text-sm text-gray-600">{label}</p>
            <p class="text-2xl font-bold text-blue-600">{value}</p>
        </div>
        <i class="{icon} text-3xl text-blue-500 opacity-50"></i>
    </div>
</div>
