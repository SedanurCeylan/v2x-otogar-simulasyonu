
import org.car2x.veins.base.connectionManager.ConnectionManager;
import org.car2x.veins.base.modules.BaseWorldUtility;
import org.car2x.veins.modules.mobility.traci.TraCIScenarioManagerForker;
import org.car2x.veins.modules.obstacle.ObstacleControl;
import org.car2x.veins.modules.world.annotations.AnnotationManager;
import org.car2x.veins.nodes.RSU;
import org.car2x.veins.nodes.Car;

network OtogarSenaryo
{
    parameters:
        double playgroundSizeX @unit(m);
        double playgroundSizeY @unit(m);
        double playgroundSizeZ @unit(m);
        int saldirganSayisi = default(12);
    submodules:
        obstacles: ObstacleControl;
        annotations: AnnotationManager;
        connectionManager: ConnectionManager;
        world: BaseWorldUtility {
            playgroundSizeX = parent.playgroundSizeX;
            playgroundSizeY = parent.playgroundSizeY;
            playgroundSizeZ = parent.playgroundSizeZ;
        }
        manager: TraCIScenarioManagerForker;
        rsu: RSU;
        saldirgan[saldirganSayisi]: RSU;
        node[0]: Car;
    connections allowunconnected:
}
