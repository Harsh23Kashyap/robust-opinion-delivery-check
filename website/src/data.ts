// Loads public/data.json, which build/project_data.py writes from validated results only.
export interface Claim { id: string; text: string; label: string; display_values: string[] }

export interface Cell {
  seed: number; grid_index: number; gamma: number; case: string; support: number;
  robust: number; robust_closed_form: number; realized: number; gap: number; robust_n: number;
  nominal: number; initial: number; perturbed: number; realized_l1_error: number; realized_residual: number;
  lsmr_istop: number; lsmr_iterations: number; eta: number; a_min_support: number;
}

export interface Level { grid_index: number; gamma: number; reading: number; allowed: number; mean: number; ok: boolean }

export interface StudyData {
  schema: number;
  package_version: string;
  data_sha256: string;
  claims: Claim[];
  seeds: number[];
  grid: number[];
  margin: number;
  primary_endpoint: number;
  decision: string;
  max_implementation_noise_loss: number;
  levels: Level[];
  cells: Cell[];
}

export async function loadData(): Promise<StudyData> {
  const res = await fetch(new URL("data.json", document.baseURI), { cache: "no-store" });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const data = (await res.json()) as StudyData;
  if (data.schema !== 1 || !Array.isArray(data.claims) || !Array.isArray(data.cells) || !Array.isArray(data.grid) || data.cells.length === 0) {
    throw new Error("unexpected data shape");
  }
  return data;
}
