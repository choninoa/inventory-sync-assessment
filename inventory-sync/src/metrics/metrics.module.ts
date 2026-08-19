import { Global, Module } from '@nestjs/common';
import { BullModule } from '@nestjs/bullmq';
import { INVENTORY_DLQ, INVENTORY_QUEUE } from '../config/configuration';
import { MetricsService } from './metrics.service';
import { MetricsController } from './metrics.controller';

@Global()
@Module({
  imports: [BullModule.registerQueue({ name: INVENTORY_QUEUE }, { name: INVENTORY_DLQ })],
  controllers: [MetricsController],
  providers: [MetricsService],
  exports: [MetricsService],
})
export class MetricsModule {}
