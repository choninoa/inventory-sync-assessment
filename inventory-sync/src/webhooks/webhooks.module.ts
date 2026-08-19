import { Module } from '@nestjs/common';
import { BullModule } from '@nestjs/bullmq';
import { INVENTORY_QUEUE } from '../config/configuration';
import { WebhooksController } from './webhooks.controller';
import { WebhooksService } from './webhooks.service';

@Module({
  imports: [BullModule.registerQueue({ name: INVENTORY_QUEUE })],
  controllers: [WebhooksController],
  providers: [WebhooksService],
})
export class WebhooksModule {}
