export function useSecurityFilter() {
  const checkPayload = (input: string) => {
    const patterns = [
      /select|insert|update|delete|drop|union|;|'|--/i,               
      /<script|onmouseover|onload|onerror|javascript:|alert\(/i,      
      /{{|{%|%}|\[\[|\]\]/i,
      /sh|bash|nc|flag|passwd|curl|wget|\|&/i 
    ];

    if (!input) return { error: false, message: "" };

    for (const pattern of patterns) {
      if (pattern.test(input)) {
        return {
          error: true,
          message: "The input is blocked, please contact the administrator"
        };
      }
    }
    return { error: false, message: "" };
  };

  return { checkPayload };
}
