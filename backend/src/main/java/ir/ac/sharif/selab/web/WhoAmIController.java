package ir.ac.sharif.selab.web;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
public class WhoAmIController {
    private static final int MAX_DELAY_MS = 2_000;

    private final String instance;
    private final String version;

    public WhoAmIController(@Value("${HOSTNAME:local}") String instance,
                           @Value("${APP_VERSION:local}") String version) {
        this.instance = instance;
        this.version = version;
    }

    @GetMapping("/api/whoami")
    public Map<String, String> whoAmI(@RequestParam(name = "delayMs", defaultValue = "0") int delayMs)
            throws InterruptedException {
        if (delayMs < 0 || delayMs >= MAX_DELAY_MS) {
            throw new BadRequestException("تأخیر باید بین صفر و ۲۰۰۰ میلی‌ثانیه باشد");
        }

        Thread.sleep(delayMs);
        return Map.of("instance", instance, "version", version);
    }
}
