# TSX vs JSX - What's the Difference?

## Quick Answer

- **`.jsx`** = JavaScript + JSX (plain JavaScript, no type checking)
- **`.tsx`** = TypeScript + JSX (JavaScript with types, catches errors early)

## Why I Used TSX

I used `.tsx` (TypeScript) because it provides:
- ✅ **Type Safety** - Catches errors before runtime
- ✅ **Better IDE Support** - Autocomplete, refactoring
- ✅ **Self-Documenting** - Types show what data structures are expected
- ✅ **Fewer Bugs** - Catches typos and wrong types early

## Example Comparison

### JSX Version (Plain JavaScript)
```jsx
// ResumeUpload.jsx
function ResumeUpload({ onSuccess }) {
  const [file, setFile] = useState(null)
  
  const handleUpload = async () => {
    const formData = new FormData()
    formData.append('file', file)
    
    const response = await axios.post('/api/upload', formData)
    onSuccess(response.data.resume_id)  // ❌ Could be undefined, no warning!
  }
  
  return <div>...</div>
}
```

### TSX Version (TypeScript)
```tsx
// ResumeUpload.tsx
interface ResumeUploadProps {
  onSuccess: (resumeId: string) => void  // ✅ Type defined!
}

function ResumeUpload({ onSuccess }: ResumeUploadProps) {
  const [file, setFile] = useState<File | null>(null)  // ✅ Type defined!
  
  const handleUpload = async () => {
    const formData = new FormData()
    formData.append('file', file)
    
    const response = await axios.post('/api/upload', formData)
    onSuccess(response.data.resume_id)  // ✅ TypeScript checks if resume_id exists!
  }
  
  return <div>...</div>
}
```

## Key Differences

| Feature | JSX | TSX |
|---------|-----|-----|
| File Extension | `.jsx` | `.tsx` |
| Type Checking | ❌ No | ✅ Yes |
| Compile-time Errors | ❌ No | ✅ Yes |
| IDE Autocomplete | ⚠️ Basic | ✅ Excellent |
| Learning Curve | ✅ Easy | ⚠️ Slightly harder |
| Runtime Performance | ✅ Same | ✅ Same (compiles to JS) |

## Both Work the Same!

**Important:** Both `.jsx` and `.tsx` compile to the **same JavaScript** in the browser!

- `.tsx` → TypeScript compiler → JavaScript → Browser
- `.jsx` → JavaScript → Browser

The browser doesn't know the difference - it's just JavaScript!

## Should You Use JSX or TSX?

### Use JSX if:
- ✅ You're new to React
- ✅ You want simpler code (no types)
- ✅ You prefer JavaScript over TypeScript
- ✅ You want faster development (no type errors)

### Use TSX if:
- ✅ You want fewer bugs
- ✅ You're working on a team (types = documentation)
- ✅ You want better IDE support
- ✅ You're building a larger application

## Converting to JSX

If you prefer `.jsx`, I can convert all files! The code will work exactly the same, just without type checking.

Would you like me to:
1. **Keep TSX** (current setup - recommended for better code quality)
2. **Convert to JSX** (simpler, no types)

Let me know your preference!
