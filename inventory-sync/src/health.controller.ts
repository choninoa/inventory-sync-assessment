import { Controller, Get } from '@nestjs/common';
import { ApiTags } from '@nestjs/swagger';

@ApiTags('ops')
@Controller('health')
export class HealthController {
  /** Liveness probe used by the compose healthcheck. */
  @Get()
  check(): { status: 'ok' } {
    return { status: 'ok' };
  }
}
