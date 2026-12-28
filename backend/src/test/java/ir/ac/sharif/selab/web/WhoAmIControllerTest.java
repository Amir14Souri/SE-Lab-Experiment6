package ir.ac.sharif.selab.web;

import org.junit.jupiter.api.Test;

import static org.assertj.core.api.Assertions.assertThat;

class WhoAmIControllerTest {
    @Test
    void acceptsTheMaximumDelayAndReportsTheBuildVersion() throws InterruptedException {
        var controller = new WhoAmIController("backend-1", "test-sha");
        assertThat(controller.whoAmI(2_000))
                .containsEntry("instance", "backend-1")
                .containsEntry("version", "test-sha");
    }
}
