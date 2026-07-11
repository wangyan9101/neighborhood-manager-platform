export interface ApiResponse<T> { data: T; message: string }
export interface PageData<T> { items: T[]; page: number; page_size: number; total: number }
export interface Admin { id: number; username: string }
export interface GameData { id:number; key:string; name:string; category:string; version:string; description?:string; format:'json'|'csv'; status:'draft'|'active'|'archived'; original_filename:string; storage_key:string; file_size:number; sha256:string; parsed_content:Record<string,unknown>|unknown[]; created_at:string; updated_at:string }
export interface GameAsset { id:number; key:string; name:string; category:string; version:string; description?:string; tags:string[]; asset_type:'image'|'audio'|'config'|'archive'|'other'; original_filename:string; storage_key:string; mime_type:string; file_extension:string; file_size:number; sha256:string; status:string; created_at:string; updated_at:string }
export interface UploadRecord { id:number; object_type:string; filename:string; file_size:number; result:'success'|'failed'; error_message?:string; operator:string; created_at:string }
export interface Summary { game_data_total:number; game_data_version_total:number; game_asset_total:number; storage_bytes:number; asset_type_counts:Record<string,number>; recent_uploads:Array<{id:number;object_type:string;filename:string;result:string;created_at:string}> }

