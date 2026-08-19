import { Controller, Get, Param } from '@nestjs/common';
import { ApiNotFoundResponse, ApiTags } from '@nestjs/swagger';
import { InventoryService } from './inventory.service';
import { ProductResponseDto } from './dto/product.response.dto';

/** B1 -- internal read API. Reads Mongo only, never the provider or the queue. */
@ApiTags('internal')
@Controller('internal/products')
export class InventoryController {
  constructor(private readonly inventory: InventoryService) {}

  /** Returns the stock currently persisted for a SKU. */
  @Get(':sku')
  @ApiNotFoundResponse({ description: 'Unknown SKU' })
  findBySku(@Param('sku') sku: string): Promise<ProductResponseDto> {
    return this.inventory.findBySku(sku);
  }
}
