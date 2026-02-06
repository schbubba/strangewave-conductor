export interface NotifyResponse {
    [key: string]: any;
    host?: string; // HOST field
    nt?: string; // Notification Type (NT field)
    nts?: string; // Notification Sub Type (NTS field)
    location?: string; // LOCATION field
    usn?: string; // Unique Service Name (USN field)
    server?: string; // SERVER field
    cacheControl?: string; // CACHE-CONTROL field
    ext?: string; // EXT field (optional)
    opt?: string; // Optional field in some responses
    nls?: string; // Optional 01-NLS field
    st?: string;
  }