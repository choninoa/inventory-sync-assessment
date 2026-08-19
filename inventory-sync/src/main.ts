import { NestFactory } from '@nestjs/core';
import { ValidationPipe } from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import { DocumentBuilder, SwaggerModule } from '@nestjs/swagger';
import { AppModule } from './app.module';

function setupSwagger(app: Parameters<typeof SwaggerModule.createDocument>[0]): void {
  // Schemas and descriptions come from the @nestjs/swagger CLI plugin
  // (introspectComments + classValidatorShim in nest-cli.json), so DTOs stay
  // free of @ApiProperty decorators.
  const config = new DocumentBuilder()
    .setTitle('Inventory sync')
    .setDescription('Webhook receiver and internal stock API')
    .setVersion('1.0')
    .addApiKey({ type: 'apiKey', name: 'x-provider-signature', in: 'header' }, 'provider-signature')
    .build();

  SwaggerModule.setup('docs', app, () => SwaggerModule.createDocument(app, config));
}

async function bootstrap(): Promise<void> {
  const app = await NestFactory.create(AppModule, {
    // Needed to verify the webhook HMAC over the exact bytes the provider signed.
    rawBody: true,
  });

  app.useGlobalPipes(new ValidationPipe({ whitelist: true, transform: true }));

  // B3 -- SIGTERM drains in-flight jobs instead of leaving them stalled.
  app.enableShutdownHooks();

  setupSwagger(app);

  const config = app.get(ConfigService);
  await app.listen(config.getOrThrow<number>('port'));
}

void bootstrap();
