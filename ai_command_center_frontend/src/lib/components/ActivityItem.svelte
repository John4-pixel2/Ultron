<!-- A single entry in the recent activity feed. -->
<script>
  export let activity;
</script>

<div class="p-4 border-b">
    <div class="flex items-center justify-between">
        <div class="flex items-center">
            <i class="fas fa-check-circle text-green-500 mr-3"></i>
            <div>
                <p class="font-medium text-gray-800">{activity.message}</p>
            </div>
        </div>
        <span class="text-xs text-gray-500">{activity.timestamp}</span>
    </div>
</div>
