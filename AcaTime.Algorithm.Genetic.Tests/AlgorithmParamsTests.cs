using AcaTime.Algorithm.Genetic.Models;
using Xunit;

namespace AcaTime.Algorithm.Genetic.Tests;

public class AlgorithmParamsTests
{
    [Fact]
    public void EvictChainHeuristics_AreOffByDefault()
    {
        var parameters = new AlgorithmParams(new Dictionary<string, string>());

        Assert.False(parameters.EvictChainTopologyHeuristic);
        Assert.False(parameters.EvictChainSingleClone);
    }

    [Fact]
    public void EvictChainHeuristics_ParseOverrides()
    {
        var parameters = new AlgorithmParams(new Dictionary<string, string>
        {
            ["EvictChainTopologyHeuristic"] = "true",
            ["EvictChainSingleClone"] = "true"
        });

        Assert.True(parameters.EvictChainTopologyHeuristic);
        Assert.True(parameters.EvictChainSingleClone);
    }
}
