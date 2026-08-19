import { Body, Controller, HttpCode, HttpStatus, Post, UseGuards } from '@nestjs/common';
import { ApiSecurity, ApiTags, ApiUnauthorizedResponse } from '@nestjs/swagger';
import { StockChangedDto } from './dto/stock-changed.dto';
import { WebhookAcceptedDto } from './dto/webhook-accepted.dto';
import { SignatureGuard } from './signature.guard';
import { WebhooksService } from './webhooks.service';

@ApiTags('webhooks')
@ApiSecurity('provider-signature')
@Controller('webhooks/provider')
@UseGuards(SignatureGuard)
export class WebhooksController {
  constructor(private readonly webhooks: WebhooksService) {}

  /**
   * Accepts a stock-change notification and returns immediately: the job is
   * queued, so no provider call or database write happens in the request.
   */
  @Post('stock-changed')
  @ApiUnauthorizedResponse({ description: 'Missing or invalid HMAC signature' })
  @HttpCode(HttpStatus.ACCEPTED)
  async stockChanged(@Body() dto: StockChangedDto): Promise<WebhookAcceptedDto> {
    await this.webhooks.enqueue(dto);
    return { accepted: true };
  }
}
