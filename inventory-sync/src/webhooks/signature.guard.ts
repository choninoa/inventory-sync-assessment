import { CanActivate, ExecutionContext, Injectable, UnauthorizedException } from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import { createHmac, timingSafeEqual } from 'node:crypto';
import type { RawBodyRequest } from '@nestjs/common';
import type { Request } from 'express';

@Injectable()
export class SignatureGuard implements CanActivate {
  constructor(private readonly config: ConfigService) {}

  canActivate(context: ExecutionContext): boolean {
    const request = context.switchToHttp().getRequest<RawBodyRequest<Request>>();
    const received = request.header('x-provider-signature');

    if (!received || !request.rawBody) throw new UnauthorizedException('missing signature');

    const secret = this.config.getOrThrow<string>('webhookSecret');
    const expected = createHmac('sha256', secret).update(request.rawBody).digest('hex');

    if (!this.matches(received, expected)) throw new UnauthorizedException('invalid signature');
    return true;
  }

  private matches(received: string, expected: string): boolean {
    const a = Buffer.from(received);
    const b = Buffer.from(expected);
    return a.length === b.length && timingSafeEqual(a, b);
  }
}
