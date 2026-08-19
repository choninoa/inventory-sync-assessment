import { Module } from '@nestjs/common';
import { BullModule } from '@nestjs/bullmq';
import { MongooseModule } from '@nestjs/mongoose';
import { INVENTORY_DLQ, INVENTORY_QUEUE } from '../config/configuration';
import { Product, ProductSchema } from './schemas/product.schema';
import { ProductRepository } from './product.repository';
import { InventoryService } from './inventory.service';
import { InventoryProcessor } from './inventory.processor';
import { InventoryController } from './inventory.controller';
import { ProviderModule } from '../provider/provider.module';

@Module({
  imports: [
    MongooseModule.forFeature([{ name: Product.name, schema: ProductSchema }]),
    BullModule.registerQueue({ name: INVENTORY_QUEUE }, { name: INVENTORY_DLQ }),
    ProviderModule,
  ],
  controllers: [InventoryController],
  providers: [ProductRepository, InventoryService, InventoryProcessor],
})
export class InventoryModule {}
