import java.awt.Color;
import java.io.File;
import java.util.*;

import org.gephi.appearance.api.*;
import org.gephi.appearance.plugin.PartitionElementColorTransformer;
import org.gephi.appearance.plugin.RankingNodeSizeTransformer;
import org.gephi.filters.api.FilterController;
import org.gephi.filters.api.Query;
import org.gephi.filters.plugin.graph.GiantComponentBuilder;
import org.gephi.graph.api.*;
import org.gephi.io.exporter.api.ExportController;
import org.gephi.io.exporter.preview.PNGExporter;
import org.gephi.io.importer.api.Container;
import org.gephi.io.importer.api.EdgeDirectionDefault;
import org.gephi.io.importer.api.ImportController;
import org.gephi.io.processor.plugin.DefaultProcessor;
import org.gephi.preview.api.*;
import org.gephi.preview.types.EdgeColor;
import org.gephi.project.api.ProjectController;
import org.gephi.project.api.Workspace;
import org.openide.util.Lookup;

/**
 * Slide 8 figure made with Gephi's own engine (Gephi Toolkit 0.10.1), following the task steps:
 * open GEXF as directed in a new workspace, keep the DrL positions (no ForceAtlas2), giant component filter,
 * colour = partition on community_name (5 largest in the Python figure's colours, rest grey),
 * size = ranking on pagerank (min 2, max 30), thin light-grey transparent edges, no labels,
 * export SVG + PNG, save the .gephi project. No Modularity is run in Gephi.
 * Args: <in.gexf> <out dir> <top-5 community names separated by '|'>
 */
public class GephiFigure {
    public static void main(String[] args) throws Exception {
        File gexf = new File(args[0]);
        File out = new File(args[1]);
        String[] top5 = args[2].split("\\|");
        Color[] palette = {new Color(0x257de0), new Color(0x00b894), new Color(0xf2a600), new Color(0x008a17), new Color(0xec4647)};
        Color grey = new Color(0xcfcfcf);

        ProjectController pc = Lookup.getDefault().lookup(ProjectController.class);
        pc.newProject();
        Workspace ws = pc.getCurrentWorkspace();

        // 1. Open as directed, new workspace
        ImportController ic = Lookup.getDefault().lookup(ImportController.class);
        Container container = ic.importFile(gexf);
        container.getLoader().setEdgeDefault(EdgeDirectionDefault.DIRECTED);
        ic.process(container, new DefaultProcessor(), ws);
        GraphModel gm = Lookup.getDefault().lookup(GraphController.class).getGraphModel(ws);
        System.out.println("imported nodes=" + gm.getGraph().getNodeCount() + " edges=" + gm.getGraph().getEdgeCount()
                + " directed=" + gm.isDirected());

        // 2. Keep layout: nothing to do (positions come from the GEXF viz:position)

        // 3. Giant component
        FilterController fc = Lookup.getDefault().lookup(FilterController.class);
        GiantComponentBuilder.GiantComponentFilter gcf = new GiantComponentBuilder.GiantComponentFilter();
        gcf.init(gm.getGraph());
        Query q = fc.createQuery(gcf);
        fc.add(q);                 // register the query in the project's filter model (as in Filters panel)
        fc.filterVisible(q);       // apply it to the visible graph ("Filter" button)
        for (int i = 0; i < 120 && gm.getGraphVisible().getNodeCount() == gm.getGraph().getNodeCount(); i++) Thread.sleep(250);
        Graph visible = gm.getGraphVisible();
        System.out.println("giant component nodes=" + visible.getNodeCount() + " edges=" + visible.getEdgeCount());

        // 4. Colour: partition on community_name
        AppearanceController ac = Lookup.getDefault().lookup(AppearanceController.class);
        AppearanceModel am = ac.getModel(ws);
        Column commCol = byTitle(gm, "community_name");
        Function colourFn = am.getNodeFunction(commCol, PartitionElementColorTransformer.class);
        Partition partition = ((PartitionFunction) colourFn).getPartition();
        List<String> top = Arrays.asList(top5);
        int coloured = 0;
        for (Object v : partition.getValues(visible)) {
            int i = top.indexOf(String.valueOf(v));
            partition.setColor(v, i >= 0 ? palette[i] : grey);
            if (i >= 0) coloured++;
        }
        System.out.println("partition values=" + partition.getValues(visible).size() + " coloured=" + coloured);
        ac.transform(colourFn);

        // 5. Size: ranking on pagerank, min 2, max 30
        Column prCol = byTitle(gm, "pagerank");
        Function sizeFn = am.getNodeFunction(prCol, RankingNodeSizeTransformer.class);
        RankingNodeSizeTransformer st = (RankingNodeSizeTransformer) sizeFn.getTransformer();
        st.setMinSize(2f);
        st.setMaxSize(30f);
        ac.transform(sizeFn);

        // 6–7. Preview: thin light-grey transparent edges, no labels, no node borders, no arrows
        PreviewController prc = Lookup.getDefault().lookup(PreviewController.class);
        PreviewModel pm = prc.getModel(ws);
        PreviewProperties p = pm.getProperties();
        p.putValue(PreviewProperty.SHOW_NODE_LABELS, Boolean.FALSE);
        p.putValue(PreviewProperty.SHOW_EDGE_LABELS, Boolean.FALSE);
        p.putValue(PreviewProperty.EDGE_COLOR, new EdgeColor(new Color(0xb4b4b4)));
        p.putValue(PreviewProperty.EDGE_THICKNESS, 0.25f);
        p.putValue(PreviewProperty.EDGE_RESCALE_WEIGHT, Boolean.TRUE);
        p.putValue(PreviewProperty.EDGE_OPACITY, 35f);
        p.putValue(PreviewProperty.EDGE_CURVED, Boolean.FALSE);
        p.putValue(PreviewProperty.ARROW_SIZE, 0f);
        p.putValue(PreviewProperty.NODE_BORDER_WIDTH, 0f);
        p.putValue(PreviewProperty.BACKGROUND_COLOR, Color.WHITE);
        prc.refreshPreview(ws);

        // 8. Export SVG + PNG, save project
        ExportController ec = Lookup.getDefault().lookup(ExportController.class);
        ec.exportFile(new File(out, "08_reply_network_gephi.svg"), ec.getExporter("svg"));
        PNGExporter png = (PNGExporter) ec.getExporter("png");
        png.setWorkspace(ws);
        png.setWidth(4000);
        png.setHeight(4000);
        png.setTransparentBackground(false);
        ec.exportFile(new File(out, "08_reply_network_gephi.png"), png);
        File proj = new File(out.getAbsoluteFile(), "reply_network.gephi");
        proj.createNewFile();   // save over an existing file: Gephi then writes a temp file and renames it
        org.gephi.project.io.SaveTask save = new org.gephi.project.io.SaveTask(pc.getCurrentProject(), proj);
        System.out.println("save task returned: " + save.run());   // synchronous save (same code the app's Save uses)
        // saving runs as a background task: wait until the file exists and its size is stable
        long last = -1; int stable = 0;
        for (int i = 0; i < 20 && stable < 2; i++) {
            Thread.sleep(500);
            long len = proj.exists() ? proj.length() : -1;
            stable = (len > 0 && len == last) ? stable + 1 : 0;
            last = len;
        }
        System.out.println("project saved: " + proj.length() + " bytes");
        System.out.println("done");
        System.exit(0);
    }

    static Column byTitle(GraphModel gm, String title) {
        for (Column c : gm.getNodeTable()) if (title.equals(c.getTitle()) || title.equals(c.getId())) return c;
        throw new IllegalStateException("no column " + title);
    }
}
