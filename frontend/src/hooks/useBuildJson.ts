function replaceEnvVariables(str: string): string {
    // Loop over all the keys in import.meta.env and replace their occurrences in the string
    for (const key in import.meta.env) {
      if (Object.prototype.hasOwnProperty.call(import.meta.env, key)) {
        const envValue = (import.meta.env as any)[key];
        // Replace all occurrences of the environment variable placeholder with the actual value
        str = str.replace(key, envValue);
      }
    }
    return str;
  }
  
  function buildJsonRecursively(obj: any): any {
    if (obj === null || obj === undefined) return obj;
  
    if (Array.isArray(obj)) {
      return obj.map(item => buildJsonRecursively(item));
    }
  
    if (typeof obj === 'string') {
      // Replace environment variables in the string
      return replaceEnvVariables(obj);
    } else if (typeof obj !== 'object') {
      return obj;
    }
  
    const result: any = {};
    for (const key in obj) {
      if (obj.hasOwnProperty(key)) {
        result[key] = buildJsonRecursively(obj[key]);
      }
    }
  
    return result;
  }

  export { buildJsonRecursively }