import { FileType, FILE_TYPE_MAPPING } from '@/types'

export class FileValidator {
  private static readonly MAX_FILE_SIZE = 50 * 1024 * 1024
  private static readonly MAX_BATCH_SIZE = 300 * 1024 * 1024
  private static readonly ALLOWED_EXTENSIONS = ['.pdf']
  private static readonly FORBIDDEN_EXTENSIONS = ['.exe', '.bat', '.sh', '.cmd', '.com']

  static validateFormat(file: File): { valid: boolean; error?: string } {
    const file_name = file.name.toLowerCase()
    const has_valid_extension = this.ALLOWED_EXTENSIONS.some(ext => file_name.endsWith(ext))
    
    if (!has_valid_extension) {
      return { valid: false, error: '仅支持PDF格式文件' }
    }
    
    const has_forbidden_extension = this.FORBIDDEN_EXTENSIONS.some(ext => file_name.endsWith(ext))
    if (has_forbidden_extension) {
      return { valid: false, error: '禁止上传可执行文件' }
    }
    
    return { valid: true }
  }

  static validateSize(file: File): { valid: boolean; error?: string } {
    if (file.size > this.MAX_FILE_SIZE) {
      return { valid: false, error: `文件大小超过限制，单文件最大${this.MAX_FILE_SIZE / 1024 / 1024}MB` }
    }
    return { valid: true }
  }

  static validateBatchSize(files: File[]): { valid: boolean; error?: string } {
    const total_size = files.reduce((sum, file) => sum + file.size, 0)
    if (total_size > this.MAX_BATCH_SIZE) {
      return { valid: false, error: `批量上传总大小超过限制，最大${this.MAX_BATCH_SIZE / 1024 / 1024}MB` }
    }
    return { valid: true }
  }

  static validate(file: File): { valid: boolean; error?: string } {
    const format_result = this.validateFormat(file)
    if (!format_result.valid) {
      return format_result
    }
    
    const size_result = this.validateSize(file)
    if (!size_result.valid) {
      return size_result
    }
    
    return { valid: true }
  }
}

export class FileNamer {
  static generateFileName(file_type: FileType): string {
    return FILE_TYPE_MAPPING[file_type]
  }
}