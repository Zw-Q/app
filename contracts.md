# Furina Bio Link - API Contracts & Implementation Plan

## Frontend Mock Data
Currently using `mockData.js` and hardcoded data in `BioLinkCard.jsx`:
- Profile image URL (Furina chibi image)
- Name: "Furina"
- Description: "Hydro Archon of Fontaine"
- Links array with 5 social media links (Facebook, Discord, Steam, GitHub, YouTube)

## Backend Implementation Plan

### 1. MongoDB Models

#### BioProfile Model
```python
{
  "_id": ObjectId,
  "name": str,
  "description": str,
  "profile_image": str (URL),
  "created_at": datetime,
  "updated_at": datetime
}
```

#### SocialLink Model
```python
{
  "_id": ObjectId,
  "profile_id": ObjectId (reference to BioProfile),
  "title": str,
  "url": str,
  "icon_type": str (facebook, discord, steam, github, youtube, etc.),
  "order": int,
  "created_at": datetime
}
```

### 2. API Endpoints

#### GET /api/profile
- Returns the bio profile data
- Response:
```json
{
  "id": "string",
  "name": "string",
  "description": "string",
  "profile_image": "string"
}
```

#### PUT /api/profile
- Updates bio profile data
- Request Body:
```json
{
  "name": "string",
  "description": "string",
  "profile_image": "string"
}
```

#### GET /api/links
- Returns all social links ordered by order field
- Response:
```json
[
  {
    "id": "string",
    "title": "string",
    "url": "string",
    "icon_type": "string",
    "order": number
  }
]
```

#### POST /api/links
- Creates a new social link
- Request Body:
```json
{
  "title": "string",
  "url": "string",
  "icon_type": "string",
  "order": number
}
```

#### PUT /api/links/{link_id}
- Updates a social link
- Request Body: Same as POST

#### DELETE /api/links/{link_id}
- Deletes a social link

### 3. Frontend Integration

#### Changes needed in BioLinkCard.jsx:
1. Remove hardcoded data
2. Add useEffect to fetch profile and links data on mount
3. Add loading state while fetching data
4. Handle API errors gracefully
5. Map icon_type from API to React icon components

#### API calls to implement:
```javascript
// Fetch profile
const fetchProfile = async () => {
  const response = await axios.get(`${API}/profile`);
  return response.data;
};

// Fetch links
const fetchLinks = async () => {
  const response = await axios.get(`${API}/links`);
  return response.data;
};
```

### 4. Initial Data Seeding
On backend startup, seed the database with:
- Default Furina profile
- 5 social links (Facebook, Discord, Steam, GitHub, YouTube)

### 5. Implementation Steps
1. Create Pydantic models in backend
2. Implement API endpoints in server.py
3. Add data seeding function
4. Test endpoints with curl
5. Update frontend to use real API
6. Remove mock data files
7. Test full integration

## Notes
- All icon mappings will be done on frontend
- Backend only stores icon_type as string identifier
- Frontend will maintain icon component mapping
- Keep the same styling and animations from mock version
