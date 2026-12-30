
# UI-Layouts Spotlight Cards - Integration Guide

## Quick Start
```bash
npx uilayouts@latest add spotlight-cards
```

## Basic Usage
```jsx
import SpotlightCards from './components/SpotlightCards';

export default function MyComponent() {
  return (
    <SpotlightCards>
      {/* Your content here */}
    </SpotlightCards>
  );
}
```

## Customization Options
- Border thickness: Change `p-[2px]` in spotlight.tsx
- Background color: Modify `bg-[#ffffff15]`
- Border radius: Adjust `rounded-lg`
- Animation: Customize with Framer Motion

## Technical Requirements
- React 16.8+
- Tailwind CSS
- TypeScript (recommended)
- Framer Motion (optional)

## Integration Complexity: Medium
- Estimated time: 2-4 hours
- Reusability score: 9/10
- Framework compatibility: React/Next.js (full), others (adaptation needed)

## Performance Tips
- Use React.memo for optimization
- Implement virtualization for large lists
- Test on target devices
- Monitor bundle size impact
