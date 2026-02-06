
export interface TokenExtraction {
  type: 'jsonPath' | 'xmlPath' | string;
  path: string;
}
