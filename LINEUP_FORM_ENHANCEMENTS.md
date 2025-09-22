# Lineup Form Enhancements - Song Selection & DateTime Fix

## Issues Fixed

### 1. **Missing Song Selection in Lineup Creation Form**
**Problem**: Users couldn't select songs when creating a new lineup - they had to create an empty lineup first, then add songs one by one.

**Solution**: Enhanced the lineup creation/edit form with comprehensive song selection interface.

### 2. **DateTime Parsing Error**
**Problem**: Service date was being sent as a simple date string, causing parsing errors on the backend.

**Solution**: Convert date input to proper ISO datetime format with timezone.

## 🎯 **New Features Added**

### **Enhanced Lineup Form**
- ✅ **Song Selection Interface** - Visual song picker during lineup creation
- ✅ **Selected Songs Preview** - Shows chosen songs with order numbers
- ✅ **PowerPoint Status Indicators** - Clear badges showing which songs have PowerPoint files
- ✅ **Easy Song Management** - Add/remove songs with single clicks
- ✅ **Song Metadata Display** - Shows artist, key, tempo for each song

### **DateTime Handling**
- ✅ **Proper ISO Format** - Converts date to `YYYY-MM-DDTHH:MM:SSZ` format
- ✅ **Timezone Support** - Adds default time (10:00 AM UTC) to date selections
- ✅ **Backward Compatibility** - Handles existing lineups with proper date parsing

## 🎨 **User Interface Improvements**

### **Song Selection Section**
```
┌─────────────────────────────────────────────────────────┐
│ Songs for Lineup                                        │
├─────────────────────────────────────────────────────────┤
│ Selected Songs (3)                          [Scrollable]│
│ ┌─────────────────────────────────────────────────────┐ │
│ │ #1 Amazing Grace - John Newton          [PPTX] [X] │ │
│ │ #2 How Great Thou Art - Carl Boberg     [PPTX] [X] │ │
│ │ #3 Blessed Assurance - Fanny Crosby  [No PPTX] [X] │ │
│ └─────────────────────────────────────────────────────┘ │
├─────────────────────────────────────────────────────────┤
│ Available Songs                             [Scrollable]│
│ ┌─────────────────────────────────────────────────────┐ │
│ │ Holy Holy Holy - Reginald Heber        [PPTX] [+]  │ │
│ │ Great Is Thy Faithfulness - T. Chisholm [PPTX] [+] │ │
│ │ Be Thou My Vision - Irish Hymn       [No PPTX] [+] │ │
│ └─────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
```

### **Visual Indicators**
- **Green PPTX Badge** - Song has PowerPoint file available
- **Yellow No PPTX Badge** - Song missing PowerPoint file
- **Order Numbers** - Shows song position in lineup (#1, #2, #3...)
- **Song Metadata** - Artist, key, tempo displayed for context

## 🔧 **Technical Implementation**

### **State Management**
```typescript
const [selectedSongsForForm, setSelectedSongsForForm] = useState<number[]>([])
```

### **DateTime Conversion**
```typescript
const formattedData = {
  ...data,
  service_date: data.service_date ? `${data.service_date}T10:00:00Z` : undefined,
  song_ids: selectedSongsForForm
}
```

### **Song Management Functions**
```typescript
const handleAddSongToForm = (songId: number) => {
  if (!selectedSongsForForm.includes(songId)) {
    setSelectedSongsForForm([...selectedSongsForForm, songId])
  }
}

const handleRemoveSongFromForm = (songId: number) => {
  setSelectedSongsForForm(selectedSongsForForm.filter(id => id !== songId))
}

const getSelectedSongsForForm = () => {
  return availableSongs.filter(song => selectedSongsForForm.includes(song.id))
}
```

## 🎯 **User Experience Flow**

### **Creating a New Lineup with Songs**
1. Click "Create Lineup" button
2. Fill in lineup details (name, date, service type, description)
3. **NEW**: Browse available songs in the "Available Songs" section
4. **NEW**: Click [+] button to add songs to lineup
5. **NEW**: See selected songs appear in "Selected Songs" section with order numbers
6. **NEW**: Remove songs with [X] button if needed
7. **NEW**: See PowerPoint availability for each song (green/yellow badges)
8. Click "Create Lineup" to save with all selected songs

### **Editing Existing Lineup**
1. Click "Edit" button on any lineup
2. Form opens with current lineup details pre-filled
3. **NEW**: Selected songs section shows current lineup songs
4. **NEW**: Add more songs from available songs section
5. **NEW**: Remove songs from selected songs section
6. Click "Update Lineup" to save changes

## 🎨 **Visual Enhancements**

### **Form Layout**
- **Two-column responsive layout** for desktop
- **Full-width sections** for song selection
- **Scrollable areas** to handle large song lists
- **Clear visual hierarchy** with proper spacing and typography

### **Interactive Elements**
- **Hover effects** on song items
- **Loading states** during form submission
- **Disabled states** for unavailable actions
- **Clear visual feedback** for all interactions

### **Accessibility**
- **Proper ARIA labels** for screen readers
- **Keyboard navigation** support
- **High contrast** color scheme
- **Clear focus indicators**

## 🔄 **Integration Benefits**

### **Seamless Workflow**
- **One-step lineup creation** - No need to create empty lineup first
- **Visual song management** - See all songs and their PowerPoint status
- **Immediate feedback** - Know which songs will work for PowerPoint generation
- **Efficient editing** - Modify song selection during lineup editing

### **PowerPoint Generation Ready**
- **Pre-validation** - See which songs have PowerPoint files before creating lineup
- **Smart indicators** - Visual cues for PowerPoint availability
- **Better planning** - Make informed decisions about song selection

### **Data Consistency**
- **Proper datetime handling** - No more parsing errors
- **Atomic operations** - Songs added during lineup creation, not separately
- **State synchronization** - Form state properly managed and cleared

This enhancement transforms the lineup creation process from a multi-step workflow into a single, comprehensive form that handles all aspects of lineup management efficiently and intuitively.
