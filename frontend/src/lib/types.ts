export type Job = {
  id: number;
  title: string;
  customer_name?: string | null;
  site_address?: string | null;
  created_at?: string;
  phone?: string | null;
  email?: string | null;
  lat?: number | null;
  lng?: number | null;
};

export type Phase = {
  id: number;
  job_id: number;
  type: string;
  status: string;
  start?: string;
  end?: string;
  crew_name?: string;
};
